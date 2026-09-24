# ThreatLens — API Reference

Base URL: `http://localhost:8000/api` · Interactive docs: `/docs`

## Health
- `GET /health` → `{status, service, version, environment}`

## Detection
- `POST /detect` — body: a network event (partial allowed) → detection result
  (threat_type, confidence, anomaly, risk_score, risk_level, per_class, evidence);
  persists a security event + alert.
- `POST /detect/batch` — array of events (max 500).

## Alerts
- `GET /alerts?limit=&level=&status=` — list alerts.
- `GET /alerts/{id}` — alert detail.
- `GET /alerts/{id}/explain` — AI analyst natural-language explanation.
- `PATCH /alerts/{id}` — body `{status}` (open|investigating|resolved|false_positive).
  Requires admin/analyst role when auth is enabled.

## Dashboard
- `GET /dashboard/stats` — totals, threats, critical/high, anomalies, current risk.
- `GET /dashboard/threats` — distribution by type/level + top sources.
- `GET /dashboard/timeline?hours=24` — hourly buckets.

## Model
- `GET /model/info` — trained models, best model, metrics, anomaly detector.

## Auth (active when AUTH_ENABLED=true)
- `GET /auth/config` → `{auth_enabled}`
- `POST /auth/login` — body `{email, password}` → `{access_token, role, name}`
- `GET /auth/me` — current user (send `Authorization: Bearer <token>`)

Default seeded users (password `threatlens`): admin@ / analyst@ / viewer@threatlens.local
