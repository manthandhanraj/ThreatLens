from sqlalchemy import (
    JSON, Boolean, Column, DateTime, Float, Integer, String,
)

from app.database.base import Base
from app.models._common import utcnow


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True)
    alert_id = Column(String(32), unique=True, index=True, nullable=False)
    event_id = Column(String(32), index=True)
    timestamp = Column(DateTime(timezone=True), default=utcnow)
    threat_type = Column(String(16), index=True)
    risk_level = Column(String(16), index=True)
    risk_score = Column(Integer, index=True)
    confidence = Column(Float)
    is_anomaly = Column(Boolean, default=False)
    status = Column(String(24), default="open", index=True)
    source_ip = Column(String(64))
    evidence = Column(JSON)
    created_at = Column(DateTime(timezone=True), default=utcnow, index=True)
    resolved_at = Column(DateTime(timezone=True))
