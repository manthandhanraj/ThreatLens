# ThreatLens — Methodology

## Dataset
NSL-KDD (KDDTrain+ 125,973 / KDDTest+ 22,544). Chosen for a clean,
duplicate-free, well-documented start with a built-in generalisation test set.
41 features + label; raw attack names mapped to 5 categories
(normal, DoS, Probe, R2L, U2R). See `phase2_dataset.md`.

## Preprocessing
A single scikit-learn `ColumnTransformer` (StandardScaler for numeric,
OneHotEncoder for categorical) fitted on train and reused unchanged at
inference, so training and serving preprocessing never drift. 121 features out.

## Supervised classification
Four models compared (Logistic Regression, Decision Tree, Random Forest,
XGBoost) with class-imbalance handling; the best is selected by **macro-F1**,
not accuracy, because the classes are highly imbalanced. On KDDTest+ Logistic
Regression generalised best (macro-F1 0.606); XGBoost had the best ROC-AUC
(0.940). DoS/Probe/normal detect well; R2L/U2R are hard due to scarcity and
novel test attacks. Full numbers in `phase3_models.md`.

## Anomaly detection
Isolation Forest trained on normal traffic only; flags deviations from the
learned baseline (ROC-AUC 0.941 normal-vs-attack). This catches behaviour the
classifier was never trained on — the "detect the unknown" half.

## Risk scoring (transparent, 0-100)
```
base            = SEVERITY[category] * (0.6 + 0.4 * confidence)
anomaly_bonus   = 0.15 * normalised anomaly score
behaviour_bonus = 0.15 * behavioural score (failed logins, error rates, volume)
risk = clamp(base + anomaly_bonus + behaviour_bonus, 0, 100)
```
Bands: LOW 0-30 | MEDIUM 31-60 | HIGH 61-80 | CRITICAL 81-100. Anomaly and
behaviour add on top of the classifier, so a "normal"-labelled but abnormal
event still raises risk. See `phase4_api.md`.

## AI analyst
Every alert can be explained in natural language using ONLY its structured
evidence (deterministic by default; optional LLM via `LLM_API_KEY`). The
explainer never invents IPs, counts or facts not present in the alert.

## Safety
Defensive only. No real systems are attacked; all data is synthetic or from a
public research dataset. The simulator generates safe synthetic events.

## Known limitations
- NSL-KDD reflects early-2000s traffic; swap in CICIDS2017 / UNSW-NB15 (same
  pipeline) for modern realism.
- U2R/R2L recall is limited by class scarcity.
- No packet capture; events are dataset-driven or simulated.

## Future scope
Real (sandboxed) capture, dataset fusion, analyst-feedback retraining loop,
alert correlation into incidents, and full RBAC enforcement.
