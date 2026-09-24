"""Detection engine: loads trained artifacts once and scores events.

Wraps the Phase 2 preprocessor + Phase 3 classifier and Isolation Forest so
the API can turn a raw event into a prediction, confidence, per-class
probabilities and an anomaly score with a single call. Artifacts are loaded
lazily and cached.
"""
from __future__ import annotations

from functools import lru_cache

import joblib
import pandas as pd

from app.ml import dataset as ds
from app.ml import preprocessing as pp
from app.ml import anomaly as an

# defaults used when an event omits a feature
_CAT_DEFAULTS = {"protocol_type": "tcp", "service": "other", "flag": "SF"}


class ModelsNotTrained(RuntimeError):
    pass


class DetectionEngine:
    def __init__(self):
        missing = [p for p in (pp.PREPROCESSOR_PATH,
                               ds.ML_MODELS / "classifier.joblib",
                               ds.ML_MODELS / "label_encoder.joblib",
                               an.IFOREST_PATH) if not p.exists()]
        if missing:
            raise ModelsNotTrained(
                "Trained artifacts missing. Run: python scripts/train_models.py"
            )
        self.pre = joblib.load(pp.PREPROCESSOR_PATH)
        self.clf = joblib.load(ds.ML_MODELS / "classifier.joblib")
        self.le = joblib.load(ds.ML_MODELS / "label_encoder.joblib")
        self.iforest = joblib.load(an.IFOREST_PATH)
        self.features = ds.feature_columns()

    def _frame(self, event: dict) -> pd.DataFrame:
        row = {}
        for col in self.features:
            val = event.get(col)
            if val is None:
                val = _CAT_DEFAULTS.get(col, 0)
            row[col] = val
        return pd.DataFrame([row], columns=self.features)

    def detect(self, event: dict) -> dict:
        x = self.pre.transform(self._frame(event))
        if hasattr(x, "toarray"):
            x = x.toarray()

        proba = self.clf.predict_proba(x)[0]
        idx = int(proba.argmax())
        category = str(self.le.classes_[idx])
        per_class = {
            str(self.le.classes_[i]): round(float(p), 4)
            for i, p in enumerate(proba)
        }
        score = float(-self.iforest.score_samples(x)[0])
        is_anomaly = bool(self.iforest.predict(x)[0] == -1)

        return {
            "threat_type": category,
            "confidence": round(float(proba[idx]), 4),
            "per_class": per_class,
            "anomaly_score": round(score, 4),
            "is_anomaly": is_anomaly,
        }


@lru_cache(maxsize=1)
def get_engine() -> DetectionEngine:
    return DetectionEngine()
