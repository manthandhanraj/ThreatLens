"""Request/response schemas for detection."""
from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class NetworkEvent(BaseModel):
    """A single security/network event.

    Common NSL-KDD feature fields are typed; any other feature column may be
    supplied as an extra field. Missing features fall back to safe defaults,
    so partial events are accepted.
    """

    model_config = ConfigDict(extra="allow")

    # optional context (not used by the model, kept on the alert)
    source_ip: Optional[str] = None
    destination: Optional[str] = None

    # frequently-set NSL-KDD features (others accepted as extras)
    protocol_type: str = "tcp"
    service: str = "other"
    flag: str = "SF"
    duration: float = 0
    src_bytes: float = 0
    dst_bytes: float = 0
    count: float = 0
    srv_count: float = 0
    serror_rate: float = 0
    rerror_rate: float = 0
    same_srv_rate: float = 0
    diff_srv_rate: float = 0
    num_failed_logins: float = 0
    logged_in: int = 0
    dst_host_count: float = 0
    dst_host_srv_count: float = 0
    dst_host_serror_rate: float = 0


class DetectionResult(BaseModel):
    event_id: str
    timestamp: str
    threat_type: str
    confidence: float
    is_anomaly: bool
    anomaly_score: float
    anomaly_normalized: float
    risk_score: int
    risk_level: str
    per_class: dict[str, float]
    evidence: dict
    source_ip: Optional[str] = None
