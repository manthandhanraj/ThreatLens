from sqlalchemy import Column, DateTime, Float, Integer, String

from app.database.base import Base
from app.models._common import utcnow


class ModelPrediction(Base):
    __tablename__ = "model_predictions"

    id = Column(Integer, primary_key=True)
    event_id = Column(String(32), index=True)
    model_name = Column(String(48))
    prediction = Column(String(16))
    confidence = Column(Float)
    anomaly_score = Column(Float)
    created_at = Column(DateTime(timezone=True), default=utcnow)
