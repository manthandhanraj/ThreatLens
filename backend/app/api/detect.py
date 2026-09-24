"""Detection endpoints: event -> ML + anomaly -> risk -> persisted alert."""
from __future__ import annotations

import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.base import get_db
from app.ml.engine import ModelsNotTrained, get_engine
from app.schemas.detection import DetectionResult, NetworkEvent
from app.services import repository as repo
from app.services import risk as risk_svc

router = APIRouter(tags=["detection"])


def run_detection(event: NetworkEvent, db: Session) -> dict:
    try:
        engine = get_engine()
    except ModelsNotTrained as exc:
        raise HTTPException(status_code=503, detail=str(exc))

    data = event.model_dump()
    result = engine.detect(data)
    scored = risk_svc.compute_risk(
        result["threat_type"], result["confidence"],
        result["anomaly_score"], data,
    )

    detection = {
        "event_id": uuid.uuid4().hex[:12],
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "threat_type": result["threat_type"],
        "confidence": result["confidence"],
        "is_anomaly": result["is_anomaly"],
        "anomaly_score": result["anomaly_score"],
        "anomaly_normalized": round(
            risk_svc.normalise_anomaly(result["anomaly_score"]), 2),
        "risk_score": scored["risk_score"],
        "risk_level": scored["risk_level"],
        "per_class": result["per_class"],
        "evidence": scored["evidence"],
        "source_ip": data.get("source_ip"),
    }
    repo.create_detection(db, data, detection)
    return detection


@router.post("/detect", response_model=DetectionResult)
def detect(event: NetworkEvent, db: Session = Depends(get_db)):
    return run_detection(event, db)


@router.post("/detect/batch", response_model=list[DetectionResult])
def detect_batch(events: list[NetworkEvent], db: Session = Depends(get_db)):
    if len(events) > 500:
        raise HTTPException(status_code=413, detail="Max 500 events per batch")
    return [run_detection(e, db) for e in events]
