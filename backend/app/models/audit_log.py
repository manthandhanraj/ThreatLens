from sqlalchemy import JSON, Column, DateTime, Integer, String

from app.database.base import Base
from app.models._common import utcnow


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, index=True)
    action = Column(String(120))
    # 'metadata' is reserved by SQLAlchemy's declarative API -> use 'meta'
    meta = Column("meta", JSON)
    timestamp = Column(DateTime(timezone=True), default=utcnow, index=True)
