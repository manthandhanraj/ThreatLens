"""Unsupervised anomaly detection with Isolation Forest.

Trained on NORMAL traffic only, so it learns a baseline of "what normal looks
like". At inference it scores how far a new event deviates from that baseline
-- this catches previously unseen behaviour that the supervised classifier was
never trained on. This is the "detect the unknown" half of the engine.
"""
from __future__ import annotations

import json

import joblib
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.metrics import roc_auc_score

from app.ml import dataset as ds
from app.ml import preprocessing as pp

RANDOM_STATE = 42
IFOREST_PATH = ds.ML_MODELS / "isolation_forest.joblib"
ANOMALY_METRICS_PATH = ds.ML_MODELS / "anomaly_metrics.json"


def anomaly_scores(model, x) -> np.ndarray:
    """Higher score = more anomalous."""
    return -model.score_samples(x)


def train_anomaly(save: bool = True) -> dict:
    ds.ML_MODELS.mkdir(parents=True, exist_ok=True)
    if not pp.PROCESSED_PATH.exists():
        pp.prepare()
    data = np.load(pp.PROCESSED_PATH, allow_pickle=True)
    x_train, x_test = data["x_train"], data["x_test"]
    y_train_bin, y_test_bin = data["y_train_bin"], data["y_test_bin"]

    normal_train = x_train[y_train_bin == 0]
    model = IsolationForest(
        n_estimators=200, contamination="auto",
        random_state=RANDOM_STATE, n_jobs=-1,
    )
    model.fit(normal_train)

    scores = anomaly_scores(model, x_test)
    roc = float(roc_auc_score(y_test_bin, scores))

    result = {
        "trained_on": "normal traffic only",
        "n_normal_train": int(normal_train.shape[0]),
        "roc_auc_normal_vs_attack": round(roc, 4),
        "score_mean_normal": round(float(scores[y_test_bin == 0].mean()), 4),
        "score_mean_attack": round(float(scores[y_test_bin == 1].mean()), 4),
    }

    if save:
        joblib.dump(model, IFOREST_PATH)
        ANOMALY_METRICS_PATH.write_text(json.dumps(result, indent=2))

    return result


if __name__ == "__main__":
    print(json.dumps(train_anomaly(), indent=2))
