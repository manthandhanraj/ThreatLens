"""Model information endpoint."""
from __future__ import annotations

import json

from fastapi import APIRouter

from app.ml import dataset as ds

router = APIRouter(tags=["model"])


def _read(path):
    return json.loads(path.read_text()) if path.exists() else None


@router.get("/model/info")
def model_info():
    metrics = _read(ds.ML_MODELS / "model_metrics.json")
    best = _read(ds.ML_MODELS / "best_model.json")
    meta = _read(ds.ML_MODELS / "metadata.json")
    anomaly = _read(ds.ML_MODELS / "anomaly_metrics.json")

    summary = None
    if metrics:
        summary = {
            name: {
                "accuracy": round(m["accuracy"], 4),
                "macro_f1": round(m["macro_f1"], 4),
                "weighted_f1": round(m["weighted_f1"], 4),
                "roc_auc_macro_ovr": m["roc_auc_macro_ovr"],
            }
            for name, m in metrics["models"].items()
        }

    return {
        "trained": metrics is not None,
        "best_model": (best or {}).get("best_model"),
        "selected_by": (best or {}).get("selected_by"),
        "classes": ds.CATEGORIES,
        "n_features": (meta or {}).get("n_features_out"),
        "model_metrics": summary,
        "anomaly_detector": anomaly,
    }
