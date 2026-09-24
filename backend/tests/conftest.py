"""Pytest setup: use an isolated SQLite DB so tests never touch real data."""
import os
from pathlib import Path

os.environ["DATABASE_URL"] = "sqlite:///./test_threatlens.db"

import pytest

_DB = Path(__file__).resolve().parents[1] / "test_threatlens.db"


@pytest.fixture(scope="session", autouse=True)
def _fresh_db():
    if _DB.exists():
        _DB.unlink()
    from app.database.base import init_db
    init_db()
    yield
    if _DB.exists():
        _DB.unlink()
