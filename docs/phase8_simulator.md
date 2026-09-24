# Phase 8 — Event Simulator

Safe, synthetic event generation — no real systems are touched. Streams events
to the running API so the dashboard updates live.

```bash
# continuous stream (~3 events/sec for 120s)
python scripts/simulate.py --url http://localhost:8000 --rate 3 --duration 120

# one-off batch
python scripts/simulate.py --once 30
```

Scenario mix: benign traffic (55%), DoS flood (18%), port scan (15%),
brute force (12%). Each event goes through the real detection + risk pipeline,
so the feed, charts and risk gauge react in real time. The dashboard's
**Run simulation** button is the in-UI equivalent (a single batch).
