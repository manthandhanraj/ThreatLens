"""Database access layer: persist detections, query alerts & dashboard stats.

Keeps all SQLAlchemy queries in one place so API routes stay thin. Timeline
bucketing is done in Python (not DB-specific SQL) so it works identically on
SQLite and PostgreSQL.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models import Alert, ModelPrediction, SecurityEvent

VALID_STATUS = {"open", "investigating", "resolved", "false_positive"}
_LEVELS = ["LOW", "MEDIUM", "HIGH", "CRITICAL"]


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def alert_to_dict(a: Alert) -> dict:
    return {
        "id": a.alert_id,
        "event_id": a.event_id,
        "timestamp": a.timestamp.isoformat() if a.timestamp else "",
        "created_at": a.created_at.isoformat() if a.created_at else "",
        "threat_type": a.threat_type,
        "risk_level": a.risk_level,
        "risk_score": a.risk_score,
        "confidence": a.confidence,
        "is_anomaly": bool(a.is_anomaly),
        "status": a.status,
        "source_ip": a.source_ip,
        "evidence": a.evidence or {},
    }


def create_detection(db: Session, event_input: dict, det: dict,
                     created_at: datetime | None = None) -> dict:
    """Persist a security event, its model prediction and an alert."""
    created_at = created_at or _utcnow()
    event_id = det["event_id"]

    db.add(SecurityEvent(
        event_id=event_id,
        timestamp=created_at,
        source_ip=event_input.get("source_ip"),
        destination=event_input.get("destination"),
        protocol_type=event_input.get("protocol_type"),
        service=event_input.get("service"),
        flag=event_input.get("flag"),
        features={k: event_input.get(k) for k in (
            "count", "srv_count", "serror_rate", "rerror_rate",
            "num_failed_logins", "src_bytes", "dst_bytes")},
        prediction=det["threat_type"],
        confidence=det["confidence"],
        anomaly_score=det["anomaly_score"],
        created_at=created_at,
    ))
    db.add(ModelPrediction(
        event_id=event_id,
        model_name="classifier",
        prediction=det["threat_type"],
        confidence=det["confidence"],
        anomaly_score=det["anomaly_score"],
        created_at=created_at,
    ))
    alert = Alert(
        alert_id=uuid.uuid4().hex[:12],
        event_id=event_id,
        timestamp=created_at,
        threat_type=det["threat_type"],
        risk_level=det["risk_level"],
        risk_score=det["risk_score"],
        confidence=det["confidence"],
        is_anomaly=det["is_anomaly"],
        status="open",
        source_ip=det.get("source_ip"),
        evidence=det.get("evidence", {}),
        created_at=created_at,
    )
    db.add(alert)
    db.commit()
    db.refresh(alert)
    return alert_to_dict(alert)


def list_alerts(db: Session, limit: int = 100, level: str | None = None,
                status: str | None = None) -> list[dict]:
    q = db.query(Alert)
    if level:
        q = q.filter(Alert.risk_level == level.upper())
    if status:
        q = q.filter(Alert.status == status)
    rows = q.order_by(Alert.created_at.desc()).limit(limit).all()
    return [alert_to_dict(a) for a in rows]


def get_alert(db: Session, alert_id: str) -> dict | None:
    a = db.query(Alert).filter(Alert.alert_id == alert_id).first()
    return alert_to_dict(a) if a else None


def update_alert_status(db: Session, alert_id: str, status: str) -> dict | None:
    a = db.query(Alert).filter(Alert.alert_id == alert_id).first()
    if a is None:
        return None
    a.status = status
    if status in ("resolved", "false_positive"):
        a.resolved_at = _utcnow()
    else:
        a.resolved_at = None
    db.commit()
    db.refresh(a)
    return alert_to_dict(a)


# ---------------- dashboard aggregations ----------------

def dashboard_stats(db: Session) -> dict:
    total_events = db.query(func.count(SecurityEvent.id)).scalar() or 0
    total_alerts = db.query(func.count(Alert.id)).scalar() or 0
    threats = db.query(func.count(Alert.id)).filter(
        Alert.threat_type != "normal").scalar() or 0
    critical = db.query(func.count(Alert.id)).filter(
        Alert.risk_level == "CRITICAL").scalar() or 0
    high = db.query(func.count(Alert.id)).filter(
        Alert.risk_level == "HIGH").scalar() or 0
    open_alerts = db.query(func.count(Alert.id)).filter(
        Alert.status == "open").scalar() or 0
    anomalies = db.query(func.count(Alert.id)).filter(
        Alert.is_anomaly.is_(True)).scalar() or 0

    recent = (db.query(Alert.risk_score)
              .order_by(Alert.created_at.desc()).limit(100).all())
    scores = sorted(r[0] for r in recent if r[0] is not None)
    # posture = 90th percentile of recent risk (reflects the worst recent
    # activity, not diluted by the volume of benign traffic)
    if scores:
        idx = int(round(0.9 * (len(scores) - 1)))
        current_risk = int(scores[idx])
        avg_risk = int(round(sum(scores) / len(scores)))
    else:
        current_risk = avg_risk = 0

    return {
        "total_events": total_events,
        "total_alerts": total_alerts,
        "threats_detected": threats,
        "critical_alerts": critical,
        "high_alerts": high,
        "open_alerts": open_alerts,
        "anomalies": anomalies,
        "current_risk": current_risk,
        "avg_risk": avg_risk,
        "current_risk_level": _level_for(current_risk),
    }


def threat_distribution(db: Session) -> dict:
    by_type = dict(
        db.query(Alert.threat_type, func.count(Alert.id))
        .group_by(Alert.threat_type).all()
    )
    by_level = dict(
        db.query(Alert.risk_level, func.count(Alert.id))
        .group_by(Alert.risk_level).all()
    )
    top_sources = [
        {"source_ip": ip, "count": c}
        for ip, c in db.query(Alert.source_ip, func.count(Alert.id))
        .filter(Alert.source_ip.isnot(None), Alert.threat_type != "normal")
        .group_by(Alert.source_ip)
        .order_by(func.count(Alert.id).desc()).limit(6).all()
    ]
    return {
        "by_type": [{"name": k, "value": v} for k, v in by_type.items()],
        "by_level": [{"name": lv, "value": by_level.get(lv, 0)} for lv in _LEVELS],
        "top_sources": top_sources,
    }


def timeline(db: Session, hours: int = 24) -> list[dict]:
    since = _utcnow() - timedelta(hours=hours)
    rows = (db.query(Alert.created_at, Alert.threat_type, Alert.risk_level)
            .filter(Alert.created_at >= since).all())

    buckets: dict[str, dict] = {}
    for created_at, threat_type, level in rows:
        if created_at is None:
            continue
        if created_at.tzinfo is None:
            created_at = created_at.replace(tzinfo=timezone.utc)
        key = created_at.strftime("%Y-%m-%dT%H:00")
        b = buckets.setdefault(key, {"time": key, "total": 0, "threats": 0,
                                     "critical": 0})
        b["total"] += 1
        if threat_type != "normal":
            b["threats"] += 1
        if level == "CRITICAL":
            b["critical"] += 1
    return [buckets[k] for k in sorted(buckets)]


def _level_for(score: int) -> str:
    if score <= 30:
        return "LOW"
    if score <= 60:
        return "MEDIUM"
    if score <= 80:
        return "HIGH"
    return "CRITICAL"
