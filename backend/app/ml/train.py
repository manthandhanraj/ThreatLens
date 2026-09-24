"""Supervised threat-classification training & comparison.

Trains four models (Logistic Regression, Decision Tree, Random Forest,
XGBoost) on the preprocessed NSL-KDD data, evaluates them with metrics that
are meaningful under heavy class imbalance (per-class + macro F1, not just
accuracy), picks the best by macro-F1, and serialises everything.
"""
from __future__ import annotations

import json

import joblib
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    roc_auc_score,
)
from sklearn.preprocessing import LabelEncoder
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.utils.class_weight import compute_sample_weight
from xgboost import XGBClassifier

from app.ml import dataset as ds
from app.ml import preprocessing as pp

RANDOM_STATE = 42

METRICS_PATH = ds.ML_MODELS / "model_metrics.json"
LABEL_ENCODER_PATH = ds.ML_MODELS / "label_encoder.joblib"
BEST_MODEL_PATH = ds.ML_MODELS / "classifier.joblib"
BEST_INFO_PATH = ds.ML_MODELS / "best_model.json"


def load_processed():
    if not pp.PROCESSED_PATH.exists():
        pp.prepare()
    data = np.load(pp.PROCESSED_PATH, allow_pickle=True)
    return data


def get_models() -> dict:
    return {
        "logistic_regression": LogisticRegression(
            max_iter=2000, class_weight="balanced", n_jobs=-1
        ),
        "decision_tree": DecisionTreeClassifier(
            class_weight="balanced", random_state=RANDOM_STATE
        ),
        "random_forest": RandomForestClassifier(
            n_estimators=200, class_weight="balanced_subsample",
            n_jobs=-1, random_state=RANDOM_STATE,
        ),
        "xgboost": XGBClassifier(
            n_estimators=300, max_depth=6, learning_rate=0.1,
            tree_method="hist", objective="multi:softprob",
            num_class=len(ds.CATEGORIES), eval_metric="mlogloss",
            n_jobs=-1, random_state=RANDOM_STATE,
        ),
    }


def _evaluate(model, x_test, y_test, class_names) -> dict:
    y_pred = model.predict(x_test)
    report = classification_report(
        y_test, y_pred, target_names=class_names,
        output_dict=True, zero_division=0,
    )
    cm = confusion_matrix(y_test, y_pred).tolist()

    roc = None
    if hasattr(model, "predict_proba"):
        try:
            proba = model.predict_proba(x_test)
            roc = float(roc_auc_score(
                y_test, proba, multi_class="ovr", average="macro"
            ))
        except Exception:
            roc = None

    return {
        "accuracy": float(accuracy_score(y_test, y_pred)),
        "balanced_accuracy": float(balanced_accuracy_score(y_test, y_pred)),
        "macro_f1": float(f1_score(y_test, y_pred, average="macro", zero_division=0)),
        "weighted_f1": float(f1_score(y_test, y_pred, average="weighted", zero_division=0)),
        "roc_auc_macro_ovr": roc,
        "per_class": {
            c: {
                "precision": round(report[c]["precision"], 4),
                "recall": round(report[c]["recall"], 4),
                "f1": round(report[c]["f1-score"], 4),
                "support": int(report[c]["support"]),
            }
            for c in class_names
        },
        "confusion_matrix": cm,
    }


def train_and_evaluate(save: bool = True) -> dict:
    ds.ML_MODELS.mkdir(parents=True, exist_ok=True)
    data = load_processed()
    x_train, x_test = data["x_train"], data["x_test"]
    y_train_raw, y_test_raw = data["y_train_multi"], data["y_test_multi"]

    le = LabelEncoder().fit(y_train_raw)
    y_train = le.transform(y_train_raw)
    y_test = le.transform(y_test_raw)
    class_names = list(le.classes_)

    sample_weight = compute_sample_weight("balanced", y_train)

    results = {}
    for name, model in get_models().items():
        if name == "xgboost":
            model.fit(x_train, y_train, sample_weight=sample_weight)
        else:
            model.fit(x_train, y_train)
        metrics = _evaluate(model, x_test, y_test, class_names)
        results[name] = metrics
        if save:
            joblib.dump(model, ds.ML_MODELS / f"model_{name}.joblib")

    best_name = max(results, key=lambda n: results[n]["macro_f1"])

    if save:
        joblib.dump(le, LABEL_ENCODER_PATH)
        best_model = joblib.load(ds.ML_MODELS / f"model_{best_name}.joblib")
        joblib.dump(best_model, BEST_MODEL_PATH)
        BEST_INFO_PATH.write_text(json.dumps(
            {"best_model": best_name, "selected_by": "macro_f1",
             "classes": class_names}, indent=2))
        METRICS_PATH.write_text(json.dumps(
            {"class_names": class_names, "models": results,
             "best_model": best_name}, indent=2))

    return {"best_model": best_name, "class_names": class_names, "models": results}


if __name__ == "__main__":
    out = train_and_evaluate()
    print(f"best model (macro-F1): {out['best_model']}")
    for name, m in out["models"].items():
        print(f"  {name:20s} acc={m['accuracy']:.4f} "
              f"macroF1={m['macro_f1']:.4f} roc={m['roc_auc_macro_ovr']}")
