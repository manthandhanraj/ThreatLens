# Phase 6 — SOC Dashboard

A dark, data-dense SOC dashboard (React + Vite + Tailwind + Recharts).

## Dashboard API (`backend/app/api/dashboard.py`)
| Endpoint | Returns |
|----------|---------|
| `GET /api/dashboard/stats` | totals, threats, critical/high counts, anomalies, current risk (90th-percentile posture) |
| `GET /api/dashboard/threats` | distribution by threat type, by risk level, top suspicious sources |
| `GET /api/dashboard/timeline?hours=24` | hourly buckets of total/threats/critical |

## UI (`frontend/src`)
Three views via the top bar:
- **Dashboard** — stat cards, a risk gauge (posture score + critical/high),
  threats-over-time area chart, threat-distribution donut, risk-level bars,
  a live monitoring feed and top suspicious sources.
- **Alerts** — filterable table (severity/status); click a row for the detail
  drawer.
- **Models** — model comparison table (accuracy / macro-F1 / ROC-AUC), best
  model highlighted, and the Isolation Forest summary.

### Alert detail drawer
Click any alert to see the risk breakdown (severity base, base component,
normalised anomaly, behavioural), the raw evidence signals, a
threat-specific recommended investigation, and buttons to change status
(open / investigating / resolved / false positive) — which persist to the DB.

### Live feel
- The dashboard polls every 6 s; the header shows a live connection indicator
  and a UTC clock.
- **Run simulation** posts a batch of randomised events through
  `/api/detect/batch`; new alerts appear in the feed and all widgets update —
  a safe, synthetic way to demo the pipeline end to end (full simulator is
  Phase 8).

## Theme
Navy `#0a1524` canvas, cyan `#38bdf8` accents, severity colours
(critical red, high orange, medium yellow, low green) — matching the ThreatLens
brand and standard SOC conventions.
