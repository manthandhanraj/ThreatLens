"""Alert schemas."""
from __future__ import annotations

from typing import Optional

from pydantic import BaseModel


class Alert(BaseModel):
    id: str
    event_id: str
    timestamp: str
    created_at: str
    threat_type: str
    risk_level: str
    risk_score: int
    confidence: float
    is_anomaly: bool
    status: str
    source_ip: Optional[str] = None
    evidence: dict


class AlertStatusUpdate(BaseModel):
    status: str  # open | investigating | resolved | false_positive
