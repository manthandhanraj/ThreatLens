"""Transparent risk-scoring engine (0-100).

Severity-dominant, deterministic and fully documented:

    base            = SEVERITY[category] * (0.6 + 0.4 * classifier_confidence)
    anomaly_bonus   = 0.15 * normalised Isolation Forest score   (0..15)
    behaviour_bonus = 0.15 * behavioural score                   (0..15)

    risk = clamp(base + anomaly_bonus + behaviour_bonus, 0, 100)

`base` equals the category severity at full confidence and never drops below
60% of it, so the predicted threat drives the score; anomaly and behaviour add
up to +30 on top. This keeps a "normal"-labelled but abnormal event from ever
looking safe, while letting a high-confidence DoS/U2R flood reach CRITICAL.

Bands:  0-30 LOW | 31-60 MEDIUM | 61-80 HIGH | 81-100 CRITICAL
"""
from __future__ import annotations

import json
import math
from functools import lru_cache

from app.ml import dataset as ds

SEVERITY = {"normal": 5, "Probe": 50, "DoS": 80, "R2L": 80, "U2R": 95}


@lru_cache(maxsize=1)
def _anomaly_bounds() -> tuple[float, float]:
    path = ds.ML_MODELS / "anomaly_metrics.json"
    if path.exists():
        m = json.loads(path.read_text())
        return (float(m.get("score_mean_normal", 0.4)),
                float(m.get("score_mean_attack", 0.55)))
    return (0.4, 0.55)


def normalise_anomaly(score: float) -> float:
    """Logistic map of the raw anomaly score to 0..100."""
    mn, ma = _anomaly_bounds()
    midpoint = (mn + ma) / 2
    span = max(ma - mn, 1e-6)
    return 100.0 / (1.0 + math.exp(-4.0 * (score - midpoint) / span))


def behavioural_score(event: dict) -> float:
    """0..100 from failed logins, connection error rates and volume."""
    b = 0.0
    b += min(float(event.get("num_failed_logins", 0) or 0), 5) * 8      # <=40
    b += float(event.get("serror_rate", 0) or 0) * 25                   # <=25
    b += float(event.get("rerror_rate", 0) or 0) * 15                   # <=15
    count = float(event.get("count", 0) or 0)
    b += 20 if count > 200 else (10 if count > 100 else 0)              # <=20
    return max(0.0, min(100.0, b))


def level_for(score: int) -> str:
    if score <= 30:
        return "LOW"
    if score <= 60:
        return "MEDIUM"
    if score <= 80:
        return "HIGH"
    return "CRITICAL"


def compute_risk(category: str, confidence: float,
                 anomaly_score: float, event: dict) -> dict:
    severity = SEVERITY.get(category, 50)
    base = severity * (0.6 + 0.4 * confidence)
    anom = normalise_anomaly(anomaly_score)
    behav = behavioural_score(event)

    raw = base + 0.15 * anom + 0.15 * behav
    risk = int(round(max(0.0, min(100.0, raw))))

    return {
        "risk_score": risk,
        "risk_level": level_for(risk),
        "evidence": {
            "severity_base": severity,
            "classifier_confidence": round(confidence, 4),
            "base_component": round(base, 2),
            "anomaly_normalized": round(anom, 2),
            "behavioural": round(behav, 2),
            "signals": {
                "num_failed_logins": event.get("num_failed_logins", 0),
                "serror_rate": event.get("serror_rate", 0),
                "rerror_rate": event.get("rerror_rate", 0),
                "count": event.get("count", 0),
            },
        },
    }
