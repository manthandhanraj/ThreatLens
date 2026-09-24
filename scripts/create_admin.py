"""Seed default users (admin / analyst / viewer). Safe to re-run.

Usage:  python scripts/create_admin.py
Default password for all three: 'threatlens' (change in production).
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1] / "backend"
sys.path.insert(0, str(BACKEND))
os.environ.setdefault("DATABASE_URL", f"sqlite:///{(BACKEND / 'threatlens.db').as_posix()}")

from app.core.security import hash_password  # noqa: E402
from app.database.base import SessionLocal, init_db  # noqa: E402
from app.models import User  # noqa: E402

USERS = [
    ("admin@threatlens.local", "Admin", "admin"),
    ("analyst@threatlens.local", "Analyst", "analyst"),
    ("viewer@threatlens.local", "Viewer", "viewer"),
]


def main() -> int:
    init_db()
    db = SessionLocal()
    try:
        for email, name, role in USERS:
            if db.query(User).filter(User.email == email).first():
                print(f"exists  {email}")
                continue
            db.add(User(email=email, name=name, role=role,
                        password_hash=hash_password("threatlens")))
            print(f"created {email} ({role})")
        db.commit()
    finally:
        db.close()
    print("default password: threatlens")
    return 0


if __name__ == "__main__":
    sys.exit(main())
