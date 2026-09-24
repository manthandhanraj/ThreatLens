# ThreatLens

**AI-powered cybersecurity monitoring, threat detection & security analysis platform** — a SOC-style system that ingests security events, classifies known threats, flags unknown anomalies, scores risk, explains alerts, and surfaces everything on a real-time dashboard.

> Defensive only. No real systems are attacked — all data is synthetic or from the public NSL-KDD research dataset.

## Status — all phases complete
| Phase | What | Docs |
|-------|------|------|
| 1 | Foundation (FastAPI + React, health) | — |
| 2 | Dataset & pipeline (NSL-KDD) | `docs/phase2_dataset.md` |
| 3 | ML engine (4 models + Isolation Forest) | `docs/phase3_models.md` |
| 4 | Detection API + risk engine | `docs/phase4_api.md` |
| 5 | Database (SQLAlchemy · SQLite/PostgreSQL) | `docs/phase5_database.md` |
| 6 | SOC dashboard (React + Recharts) | `docs/phase6_dashboard.md` |
| 7 | AI security analyst | `docs/phase7_ai_analyst.md` |
| 8 | Event simulator | `docs/phase8_simulator.md` |
| 9 | Docker (compose: db + api + web) | `docs/phase9_docker.md` |
| 10 | Testing (16 tests) | `docs/phase10_testing.md` |
| 11 | Architecture · methodology · API ref | `docs/architecture.md`, `docs/methodology.md`, `docs/api-reference.md` |
| + | Auth (JWT, roles — optional) | in `docs/api-reference.md` |

## Stack
FastAPI · scikit-learn · XGBoost · Isolation Forest · SQLAlchemy (SQLite/PostgreSQL) · React 18 + Vite + Tailwind + Recharts · JWT auth · Docker.

## Easiest way to run — one command

From the project root:

```bash
python run.py
```

On Windows you can also just double-click **start.bat** (macOS/Linux: **start.sh**).

It creates the backend venv, installs backend + frontend dependencies on the
first run, starts both servers, and opens the dashboard automatically. Stop with
Ctrl+C. Use `python run.py --skip-install` for faster restarts.

## Quick start (local, zero setup)

### Backend
```bash
cd backend
python -m venv venv
# Windows:  venv\Scripts\activate    macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
Health `http://localhost:8000/api/health` · API docs `http://localhost:8000/docs`.
The trained model, preprocessor and anomaly detector ship in `ml_models/`, and a
seeded `backend/threatlens.db` ships too, so detection and the dashboard work out
of the box.

### Frontend
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173` → the **SOC dashboard** (already populated). Click
**Run simulation** for live events, or open any alert for its AI explanation,
evidence and risk breakdown.

### Live simulator (optional)
```bash
python scripts/simulate.py --rate 3 --duration 120   # backend must be running
```

## Docker (full stack + PostgreSQL)
```bash
docker compose up --build
```
Frontend `:5173` · Backend `:8000` · Postgres `:5432`. See `docs/phase9_docker.md`.

## Regenerate ML / data (optional)
```bash
python scripts/download_data.py
cd backend && python -m app.ml.preprocessing
cd .. && python scripts/train_models.py     # 4 models + Isolation Forest + plots
python scripts/run_eda.py
python scripts/seed_events.py --count 500 --reset   # repopulate dashboard
```

## Authentication (optional)
Off by default (dashboard loads directly). To enable:
```
# backend/.env
AUTH_ENABLED=true
```
```bash
python scripts/create_admin.py    # seeds admin/analyst/viewer, password: threatlens
```
Roles: admin, analyst (can change alert status), viewer.

## Tests
```bash
cd backend && pytest      # 16 tests
```

## Layout
```
backend/app/  api/  ml/  services/  schemas/  models/  core/  database/
frontend/src/ api/  components/  pages/
data/  ml_models/  scripts/  docs/  docker-compose.yml
```

## Limitations & future scope
NSL-KDD is early-2000s traffic (swap in CICIDS2017/UNSW-NB15 via the same pipeline);
U2R/R2L recall limited by class scarcity; events are dataset-driven or simulated
(no live capture). Future: sandboxed capture, dataset fusion, analyst-feedback
retraining, incident correlation, full RBAC. See `docs/methodology.md`.
