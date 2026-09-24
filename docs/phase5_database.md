# Phase 5 — Database

Persistence via **SQLAlchemy**, so the app is database-agnostic.

- **Default:** SQLite (`sqlite:///./threatlens.db`) — zero setup, runs anywhere.
- **Production:** PostgreSQL — set `DATABASE_URL` in `backend/.env`:
  ```
  DATABASE_URL=postgresql+psycopg://threatlens:threatlens@localhost:5432/threatlens
  ```
  then `pip install -r requirements-postgres.txt`.

Tables are created automatically on startup (`init_db()`), no migration step
needed for development.

## Schema (`backend/app/models/`)
| Table | Purpose |
|-------|---------|
| `security_events` | every ingested event + its prediction/confidence/anomaly score |
| `alerts` | one alert per detection: threat type, risk level/score, status, evidence |
| `model_predictions` | per-model prediction record (extensible to many models) |
| `users` | id, name, email, password_hash, role (admin/analyst/viewer) — Phase auth |
| `audit_logs` | user actions for accountability |

## Data access (`backend/app/services/repository.py`)
All queries live in one repository layer: `create_detection` (writes event +
prediction + alert in one transaction), alert list/get/status-update, and the
dashboard aggregations (stats, threat distribution, timeline). Timeline
bucketing is done in Python so it behaves identically on SQLite and PostgreSQL.

## Seeding for a lifelike demo
```bash
python scripts/seed_events.py --count 500 --hours 24 --reset
```
Replays NSL-KDD rows through the real engine and stores 500+ detections spread
over the last 24h (plus a few genuine worst-case events), so the dashboard is
populated on first launch. The shipped `backend/threatlens.db` is already
seeded — delete it and re-run the command for a fresh set.
