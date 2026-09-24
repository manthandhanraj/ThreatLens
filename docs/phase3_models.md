# Phase 3 — ML Detection Engine

Two complementary engines are trained on the Phase 2 preprocessed data:
a **supervised classifier** (known threat categories) and an **unsupervised
anomaly detector** (previously unseen behaviour).

## Supervised: threat classification (5 classes)
Four models trained with class-imbalance handling (`class_weight="balanced"`,
and balanced `sample_weight` for XGBoost). Selected the best by **macro-F1**,
not accuracy, because accuracy is dominated by the huge normal/DoS classes.

Evaluated on the held-out **KDDTest+** set (contains novel attack subtypes).

| Model | Accuracy | Macro-F1 | Weighted-F1 | ROC-AUC (OvR) |
|-------|:--------:|:--------:|:-----------:|:-------------:|
| Logistic Regression | 0.791 | **0.606** | 0.777 | 0.919 |
| XGBoost | 0.775 | 0.579 | 0.743 | **0.940** |
| Decision Tree | 0.741 | 0.508 | 0.697 | 0.712 |
| Random Forest | 0.737 | 0.479 | 0.690 | 0.929 |

**Best by macro-F1: Logistic Regression** (saved as
`ml_models/classifier.joblib`). XGBoost has the strongest ROC-AUC and is the
best *ranking* model; Logistic Regression generalises best to the shifted test
distribution once classes are balanced.

### Why these numbers are healthy (not a bug)
KDDTest+ is deliberately hard — it contains attack subtypes absent from
training. Published NSL-KDD test accuracies sit around 75-82%, so ~79% here is
in the expected range. The tree models score slightly lower because they
overfit the training distribution and transfer less well to the novel test
attacks.

### Per-class performance (best model)
| Class | Precision | Recall | F1 | Support |
|-------|:---------:|:------:|:--:|:-------:|
| DoS    | 0.919 | 0.831 | 0.873 | 7460 |
| Probe  | 0.824 | 0.846 | 0.835 | 2421 |
| normal | 0.734 | 0.914 | 0.814 | 9711 |
| R2L    | 0.888 | 0.235 | 0.372 | 2885 |
| U2R    | 0.078 | 0.537 | 0.136 | 67 |

DoS, Probe and normal are detected well. R2L and U2R stay weak — they are rare
in training (995 and 52 records) and shift heavily at test time. This is the
concrete cost of class imbalance that the macro-F1 metric exposes and plain
accuracy hides.

### Top signals (feature importance, XGBoost)
`flag_S0`, `service_eco_i`, `service_telnet`, `service_smtp`, `count`,
`dst_host_serror_rate`, `num_failed_logins`, `protocol_type_icmp` — i.e.
connection-error flags, failed logins and connection-rate features, which
match real intrusion indicators.

## Unsupervised: Isolation Forest
Trained on **normal traffic only** (67,343 records), so it models a baseline
of normal behaviour and flags deviations — catching attacks the supervised
model never saw.

- ROC-AUC (normal vs attack, on test): **0.941**
- Attacks score clearly higher (more anomalous) than normal traffic.
- Saved as `ml_models/isolation_forest.joblib`.

This is the "detect the unknown" half: the classifier says *what* a known
threat is; the anomaly detector says *this looks abnormal* even with no label.

## Artifacts
- `ml_models/model_<name>.joblib` — all four trained classifiers
- `ml_models/classifier.joblib` — best model (used by the API)
- `ml_models/label_encoder.joblib`, `ml_models/isolation_forest.joblib`
- `ml_models/model_metrics.json`, `ml_models/anomaly_metrics.json`
- Plots in `docs/models/` (comparison, per-model confusion matrices,
  feature importance, anomaly score histogram)

## Reproduce
```bash
python scripts/train_models.py
```
