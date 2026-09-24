"""Alert management + AI analyst explanation."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.deps import require_role
from app.database.base import get_db
from app.schemas.alerts import Alert, AlertStatusUpdate
from app.services import analyst
from app.services import repository as repo

router = APIRouter(tags=["alerts"])


@router.get("/alerts", response_model=list[Alert])
def list_alerts(limit: int = Query(100, ge=1, le=1000), level: str | None = None,
                status: str | None = None, db: Session = Depends(get_db)):
    return repo.list_alerts(db, limit=limit, level=level, status=status)


@router.get("/alerts/{alert_id}", response_model=Alert)
def get_alert(alert_id: str, db: Session = Depends(get_db)):
    alert = repo.get_alert(db, alert_id)
    if alert is None:
        raise HTTPException(status_code=404, detail="Alert not found")
    return alert


@router.get("/alerts/{alert_id}/explain")
def explain(alert_id: str, db: Session = Depends(get_db)):
    alert = repo.get_alert(db, alert_id)
    if alert is None:
        raise HTTPException(status_code=404, detail="Alert not found")
    return analyst.explain_alert(alert)


@router.patch("/alerts/{alert_id}", response_model=Alert)
def update_alert(alert_id: str, update: AlertStatusUpdate,
                 db: Session = Depends(get_db),
                 _=Depends(require_role("admin", "analyst"))):
    if update.status not in repo.VALID_STATUS:
        raise HTTPException(status_code=422,
                            detail=f"status must be one of {sorted(repo.VALID_STATUS)}")
    alert = repo.update_alert_status(db, alert_id, update.status)
    if alert is None:
        raise HTTPException(status_code=404, detail="Alert not found")
    return alert
