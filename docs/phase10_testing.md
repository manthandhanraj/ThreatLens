# Phase 10 — Testing

`cd backend && pytest` — 16 tests.

- `test_detect.py` — health, detection schema, risk ordering, alert
  persist/patch, dashboard endpoints, model info (skip if models untrained).
- `test_risk.py` — risk bands, bounds, DoS>normal, behavioural signals.
- `test_analyst.py` — AI explainer shape + evidence-grounded (rule-based).
- `test_auth.py` — password hashing, JWT round-trip, login flow.

Tests use an isolated SQLite DB (`conftest.py`) so they never touch real data.
