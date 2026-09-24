# Phase 2 — Dataset & Data Pipeline

## Dataset choice: NSL-KDD

Compared candidates: NSL-KDD, CICIDS2017, UNSW-NB15, CIDDS-001.

**NSL-KDD selected for the first working version** because it is small
(~148k rows total), clean, has no duplicate-record bias (the flaw it was
created to fix in KDD'99), ships with a dedicated train/test split, and lets
the full pipeline be built and understood quickly. Once the end-to-end system
works, the same pipeline can be pointed at a heavier modern dataset
(CICIDS2017 / UNSW-NB15) for the "production" version.

## Files
- `data/raw/KDDTrain+.txt` — 125,973 records
- `data/raw/KDDTest+.txt` — 22,544 records
- Download reproducibly with `python scripts/download_data.py`.

## Features & labels
- 41 features + `label` + `difficulty` per record.
- 3 categorical features: `protocol_type`, `service`, `flag`.
- `num_outbound_cmds` is constant (all zeros) -> dropped, carries no signal.
- `difficulty` is an NSL-KDD metadata column, not a feature -> dropped.
- Raw attack names mapped to **5 categories**: normal, DoS, Probe, R2L, U2R
  (mapping in `backend/app/ml/dataset.py`). A binary `normal vs attack` label
  is also produced.

## Preprocessing pipeline
Implemented as a single scikit-learn `ColumnTransformer`
(`backend/app/ml/preprocessing.py`):
- numeric features -> `StandardScaler`
- categorical features -> `OneHotEncoder(handle_unknown="ignore")`
  (so unseen `service` values in the test set don't break inference)

Fitted on **train only**, then applied to test. The fitted object is saved to
`ml_models/preprocessor.joblib` and reused unchanged at inference time, so
training and serving preprocessing can never drift apart.

Output: **121 features** after one-hot encoding (37 numeric + 84 one-hot).
Processed arrays -> `data/processed/nsl_kdd_processed.npz`;
metadata -> `ml_models/metadata.json`.

## Key EDA findings (train set)
Class distribution (plots in `docs/eda/`):

| Category | Train | Test |
|----------|------:|-----:|
| normal   | 67,343 | 9,711 |
| DoS      | 45,927 | 7,460 |
| Probe    | 11,656 | 2,421 |
| R2L      | 995 | 2,885 |
| U2R      | 52 | 67 |

Two things matter for modelling:
1. **Severe class imbalance** — U2R has only 52 train records, R2L 995.
   Overall accuracy will be misleading; we must judge models on per-class
   recall / precision / F1 (addressed in Phase 3).
2. **Train/test distribution shift** — R2L jumps from 995 (train) to 2,885
   (test) and the test set contains novel attack subtypes. This is by design
   in NSL-KDD and makes it a genuine generalisation test, not a memorisation
   one.

## Reproduce
```bash
python scripts/download_data.py
cd backend && python -m app.ml.preprocessing   # builds preprocessor + processed arrays
cd .. && python scripts/run_eda.py             # writes plots to docs/eda/
```

## Limitations
- NSL-KDD reflects early-2000s traffic; attack patterns are dated.
- U2R/R2L scarcity limits how well those classes can be learned.
- Next step for realism: swap in CICIDS2017 / UNSW-NB15 using the same
  modular pipeline.
