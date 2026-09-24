"""Database engine, session and Base.

DB-agnostic via SQLAlchemy. Defaults to a local SQLite file so the app runs
with zero setup; set DATABASE_URL to a PostgreSQL URL for production.
"""
from __future__ import annotations

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from app.config import settings

_url = settings.database_url
_connect_args = {"check_same_thread": False} if _url.startswith("sqlite") else {}

engine = create_engine(_url, connect_args=_connect_args, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()


def get_db():
    """FastAPI dependency: yields a session and always closes it."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Create all tables (idempotent). Imports models so they register."""
    from app import models  # noqa: F401
    Base.metadata.create_all(bind=engine)
