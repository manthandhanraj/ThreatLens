from sqlalchemy import Column, DateTime, Integer, String

from app.database.base import Base
from app.models._common import utcnow


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    name = Column(String(120))
    email = Column(String(200), unique=True, index=True, nullable=False)
    password_hash = Column(String(255))
    role = Column(String(24), default="viewer")  # admin | analyst | viewer
    created_at = Column(DateTime(timezone=True), default=utcnow)
