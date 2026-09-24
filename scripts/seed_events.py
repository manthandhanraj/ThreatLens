"""Seed the database with realistic detections for the dashboard demo.

Replays NSL-KDD rows through the real detection engine + risk engine and
stores the results with timestamps spread over the last N hours, so the
dashboard shows a populated, lifelike SOC view on first launch.

Usage:
    python scripts/seed_events.py --count 500 --hours 24 --reset
"""
from __future__ import annotations

import argparse
import os
import random
import sys
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / "backend"
sys.path.insert(0, str(BACKEND))
# make seed + server share the same sqlite file (backend/threatlens.db)
os.environ.setdefault("DATABASE_URL", f"sqlite:///{(BACKEND / 'threatlens.db').as_posix()}")

from app.database.base import SessionLocal, init_db  # noqa: E402
from app.ml import dataset as ds  # noqa: E402
from app.ml.engine import get_engine  # noqa: E402
from app.models import Alert, ModelPrediction, SecurityEvent  # noqa: E402
from app.services import repository as repo  # noqa: E402
from app.services import risk as risk_svc  # noqa: E402

SUSPICIOUS_IPS = ["45.9.2.7", "185.220.101.4", "103.75.190.22",
                  "91.219.236.19", "212.34.9.55"]
INTERNAL_IPS = ["10.0.0.9", "10.0.0.15", "10.0.1.4", "192.168.1.22",
                "192.168.1.40", "10.0.2.7"]


def _pick_ip(is_attack: bool) -> str:
    if is_attack:
        return random.choice(SUSPICIOUS_IPS if random.random() < 0.7
                             else INTERNAL_IPS)
    return random.choice(INTERNAL_IPS)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--count", type=int, default=500)
    ap.add_argument("--hours", type=int, default=24)
    ap.add_argument("--reset", action="store_true")
    args = ap.parse_args()

    init_db()
    engine = get_engine()

    src = ds.TEST_FILE if ds.TEST_FILE.exists() else ds.TRAIN_FILE
    df = ds.load_raw(src)
    feats = ds.feature_columns()
    sample = df.sample(min(args.count, len(df)), random_state=random.randint(1, 9999))

    db = SessionLocal()
    try:
        if args.reset:
            for model in (Alert, ModelPrediction, SecurityEvent):
                db.query(model).delete()
            db.commit()
            print("cleared existing rows")

        now = datetime.now(timezone.utc)
        inserted = 0
        for _, row in sample.iterrows():
            data = {c: row[c] for c in feats}
            result = engine.detect(data)
            is_attack = result["threat_type"] != "normal"
            data["source_ip"] = _pick_ip(is_attack)
            scored = risk_svc.compute_risk(
                result["threat_type"], result["confidence"],
                result["anomaly_score"], data)

            # recency-biased timestamp within the window
            hours_ago = (random.random() ** 2) * args.hours
            created = now - timedelta(hours=hours_ago)

            detection = {
                "event_id": uuid.uuid4().hex[:12],
                "threat_type": result["threat_type"],
                "confidence": result["confidence"],
                "is_anomaly": result["is_anomaly"],
                "anomaly_score": result["anomaly_score"],
                "risk_score": scored["risk_score"],
                "risk_level": scored["risk_level"],
                "evidence": scored["evidence"],
                "source_ip": data["source_ip"],
            }
            repo.create_detection(db, data, detection, created_at=created)
            inserted += 1

        # a handful of genuine worst-case, multi-signal events -> real CRITICALs
        severe = []
        for i in range(15):
            severe.append({
                "protocol_type": "tcp", "service": random.choice(["private", "telnet", "ftp"]),
                "flag": "S0", "count": 480 + i, "srv_count": 480 + i,
                "serror_rate": 1.0, "same_srv_rate": 1.0, "dst_host_count": 255,
                "dst_host_serror_rate": 1.0, "num_failed_logins": 5,
                "root_shell": 1, "num_shells": 2, "su_attempted": 2, "hot": 28,
            })
        for ev in severe:
            result = engine.detect(ev)
            ev["source_ip"] = random.choice(SUSPICIOUS_IPS)
            scored = risk_svc.compute_risk(result["threat_type"], result["confidence"],
                                           result["anomaly_score"], ev)
            created = now - timedelta(hours=(random.random() ** 2) * 3)
            repo.create_detection(db, ev, {
                "event_id": uuid.uuid4().hex[:12],
                "threat_type": result["threat_type"], "confidence": result["confidence"],
                "is_anomaly": result["is_anomaly"], "anomaly_score": result["anomaly_score"],
                "risk_score": scored["risk_score"], "risk_level": scored["risk_level"],
                "evidence": scored["evidence"], "source_ip": ev["source_ip"],
            }, created_at=created)
            inserted += 1

        stats = repo.dashboard_stats(db)
        print(f"seeded {inserted} events")
        print(f"  total_events={stats['total_events']} threats={stats['threats_detected']} "
              f"critical={stats['critical_alerts']} high={stats['high_alerts']} "
              f"current_risk={stats['current_risk']}")
    finally:
        db.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
