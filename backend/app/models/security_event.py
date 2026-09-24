from sqlalchemy import JSON, Column, DateTime, Float, Integer, String

from app.database.base import Base
from app.models._common import utcnow


class SecurityEvent(Base):
    __tablename__ = "security_events"

    id = Column(Integer, primary_key=True)
    event_id = Column(String(32), unique=True, index=True, nullable=False)
    timestamp = Column(DateTime(timezone=True), default=utcnow)
    source_ip = Column(String(64))
    destination = Column(String(128))
    protocol_type = Column(String(16))
    service = Column(String(48))
    flag = Column(String(16))
    features = Column(JSON)
    prediction = Column(String(16))
    confidence = Column(Float)
    anomaly_score = Column(Float)
    created_at = Column(DateTime(timezone=True), default=utcnow, index=True)
