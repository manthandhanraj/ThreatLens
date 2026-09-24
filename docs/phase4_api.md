# Phase 4 — Detection API

Wires the Phase 2 preprocessor and Phase 3 models into FastAPI. One event flows:

```
NetworkEvent -> preprocessor -> classifier + Isolation Forest -> risk engine -> alert
```

## Endpoints
| Method | Path | Purpose |
|--------|------|---------|
| POST | `/api/detect` | Score a single event -> full detection result + creates an alert |
| POST | `/api/detect/batch` | Score up to 500 events |
| GET | `/api/alerts` | List alerts (filters: `limit`, `level`, `status`) |
| GET | `/api/alerts/{id}` | Alert detail |
| PATCH | `/api/alerts/{id}` | Change status (open / investigating / resolved / false_positive) |
| GET | `/api/model/info` | Trained models, best model, metrics, anomaly detector |

Interactive docs at `http://localhost:8000/docs`.

## Detection engine (`app/ml/engine.py`)
Loads the fitted preprocessor, best classifier, label encoder and Isolation
Forest once (cached). Accepts a partial event — missing NSL-KDD features fall
back to safe defaults — builds a single-row frame in the exact training column
order, and returns prediction, confidence, per-class probabilities and an
anomaly score. If artifacts are missing it returns HTTP 503 telling you to run
training.

## Risk engine (`app/services/risk.py`)
Transparent 0-100 score (documented in the module):

```
threat_component = SEVERITY[category] * classifier_confidence
anomaly          = logistic-normalised Isolation Forest score        (0-100)
behavioural      = failed logins + serror/rerror rates + volume       (0-100)

risk = 0.5*threat_component + 0.3*anomaly + 0.2*behavioural   (clamped 0-100)
```
`SEVERITY = normal 5 | Probe 45 | DoS 70 | R2L 75 | U2R 90`
Bands: `0-30 LOW | 31-60 MEDIUM | 61-80 HIGH | 81-100 CRITICAL`

Anomaly and behaviour are added independently of the classifier, so an event
labelled "normal" that behaves abnormally still raises risk — defence in depth
on top of the classifier.

## Example (live)
| Scenario | Predicted | Conf | Anomaly | Risk | Level |
|----------|-----------|:----:|:-------:|:----:|:-----:|
| SYN flood (flag S0, count 511, serror 1.0) | DoS | 1.00 | 97 | 73 | HIGH |
| Port scan (flag REJ, rerror 1.0) | Probe | 0.98 | 90 | 52 | MEDIUM |
| Repeated failed logins | normal | 0.57 | 53 | 25 | LOW |
| Normal web request | normal | 0.99 | 29 | 11 | LOW |

Every result carries an `evidence` object (severity base, confidence, threat
component, normalised anomaly, behavioural score and the raw signals) so the
score is fully explainable — and ready for the Phase 7 AI analyst layer.

## Alerts
Every detection is stored as an alert (in-memory `AlertStore`, swapped for
PostgreSQL in Phase 5) with a status an analyst can update.

## Tests
`backend/tests/test_detect.py` — schema validity, risk ordering, alert
create/fetch/patch, model info. Auto-skips if models aren't trained.
Run: `cd backend && pytest`.
