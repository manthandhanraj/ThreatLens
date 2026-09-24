# Phase 9 — Docker

Full stack in three containers via Docker Compose: PostgreSQL + FastAPI backend
+ React (built and served by nginx, which also proxies `/api` to the backend).

## Run
```bash
docker compose up --build
```
- Frontend: http://localhost:5173
- Backend:  http://localhost:8000/docs
- Postgres: localhost:5432 (threatlens / threatlens)

The backend uses PostgreSQL automatically (via `DATABASE_URL` in the compose
file). Tables are created on startup.

## Seed & create users inside the running backend (optional)
```bash
docker compose exec backend python scripts/seed_events.py --count 500 --reset
docker compose exec backend python scripts/create_admin.py
```
(For local dev without Docker, just run the app on SQLite — see the README.)

## Files
- `backend/Dockerfile` — Python 3.12 slim, installs deps + psycopg for Postgres
- `frontend/Dockerfile` — Node build stage -> nginx serve stage
- `frontend/nginx.conf` — SPA routing + `/api` reverse proxy to `backend:8000`
- `docker-compose.yml` — db + backend + frontend with a healthcheck on Postgres
