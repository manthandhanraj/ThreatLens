"""Auth dependencies. Enforced only when settings.auth_enabled is True."""
from __future__ import annotations

from fastapi import Depends, Header, HTTPException
from sqlalchemy.orm import Session

from app.config import settings
from app.core.security import decode_token
from app.database.base import get_db
from app.models import User


def current_user(authorization: str | None = Header(default=None),
                 db: Session = Depends(get_db)):
    if not settings.auth_enabled:
        return None  # auth off -> open access
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Not authenticated")
    payload = decode_token(authorization.split(" ", 1)[1])
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    user = db.query(User).filter(User.email == payload.get("sub")).first()
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    return user


def require_role(*roles: str):
    def checker(user=Depends(current_user)):
        if not settings.auth_enabled:
            return user
        if user is None or user.role not in roles:
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        return user
    return checker
