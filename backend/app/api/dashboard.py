"""Dashboard aggregation endpoints for the SOC UI."""
from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.base import get_db
from app.services import repository as repo

router = APIRouter(tags=["dashboard"], prefix="/dashboard")


@router.get("/stats")
def stats(db: Session = Depends(get_db)):
    return repo.dashboard_stats(db)


@router.get("/threats")
def threats(db: Session = Depends(get_db)):
    return repo.threat_distribution(db)


@router.get("/timeline")
def timeline(hours: int = Query(24, ge=1, le=168), db: Session = Depends(get_db)):
    return repo.timeline(db, hours=hours)
