"""Authentication endpoints (JWT). Active when AUTH_ENABLED=true."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.config import settings
from app.core.deps import current_user
from app.core.security import create_token, verify_password
from app.database.base import get_db
from app.models import User
from app.schemas.auth import LoginRequest, TokenResponse, UserOut

router = APIRouter(tags=["auth"], prefix="/auth")


@router.get("/config")
def auth_config():
    return {"auth_enabled": settings.auth_enabled}


@router.post("/login", response_model=TokenResponse)
def login(body: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == body.email).first()
    if user is None or not verify_password(body.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    token = create_token(user.email, user.role)
    return TokenResponse(access_token=token, role=user.role, name=user.name)


@router.get("/me", response_model=UserOut)
def me(user=Depends(current_user)):
    if user is None:
        return UserOut(email="anonymous", name="Anonymous", role="viewer")
    return UserOut(email=user.email, name=user.name, role=user.role)
