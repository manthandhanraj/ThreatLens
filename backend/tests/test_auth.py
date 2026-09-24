"""Auth: hashing, tokens, and the login flow."""
from fastapi.testclient import TestClient

from app.core.security import (create_token, decode_token, hash_password,
                               verify_password)
from app.database.base import SessionLocal
from app.main import app
from app.models import User

client = TestClient(app)


def test_password_hash_roundtrip():
    h = hash_password("secret123")
    assert h != "secret123"
    assert verify_password("secret123", h)
    assert not verify_password("wrong", h)


def test_token_roundtrip():
    tok = create_token("a@b.com", "admin")
    payload = decode_token(tok)
    assert payload["sub"] == "a@b.com" and payload["role"] == "admin"


def test_login_flow():
    db = SessionLocal()
    try:
        if not db.query(User).filter(User.email == "t@t.com").first():
            db.add(User(email="t@t.com", name="T", role="analyst",
                        password_hash=hash_password("pw12345")))
            db.commit()
    finally:
        db.close()

    ok = client.post("/api/auth/login", json={"email": "t@t.com", "password": "pw12345"})
    assert ok.status_code == 200
    body = ok.json()
    assert body["role"] == "analyst" and body["access_token"]

    bad = client.post("/api/auth/login", json={"email": "t@t.com", "password": "nope"})
    assert bad.status_code == 401

    assert client.get("/api/auth/config").json()["auth_enabled"] in (True, False)
