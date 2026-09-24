"""Phase 3 orchestrator: train models, run anomaly detector, make plots.

Usage:  python scripts/train_models.py
Outputs: ml_models/*.joblib, ml_models/model_metrics.json,
         docs/models/*.png
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import joblib

from app.ml import dataset as ds
from app.ml import preprocessing as pp
from app.ml import train as tr
from app.ml import anomaly as an

OUT = ROOT / "docs" / "models"


def _save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(OUT / name, dpi=120)
    plt.close(fig)
    print(f"saved docs/models/{name}")


def plot_comparison(metrics):
    models = list(metrics["models"])
    acc = [metrics["models"][m]["accuracy"] for m in models]
    mf1 = [metrics["models"][m]["macro_f1"] for m in models]
    x = np.arange(len(models))
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(x - 0.2, acc, 0.4, label="accuracy", color="#94a3b8")
    ax.bar(x + 0.2, mf1, 0.4, label="macro F1", color="#38bdf8")
    ax.set_xticks(x); ax.set_xticklabels(models, rotation=15)
    ax.set_ylim(0, 1); ax.set_title("Model comparison")
    ax.legend()
    _save(fig, "model_comparison.png")


def plot_confusion(name, cm, class_names):
    cm = np.array(cm, dtype=float)
    norm = cm / cm.sum(axis=1, keepdims=True).clip(min=1)
    fig, ax = plt.subplots(figsize=(5.5, 4.5))
    im = ax.imshow(norm, cmap="Blues", vmin=0, vmax=1)
    ax.set_xticks(range(len(class_names))); ax.set_yticks(range(len(class_names)))
    ax.set_xticklabels(class_names, rotation=45, ha="right"); ax.set_yticklabels(class_names)
    ax.set_xlabel("predicted"); ax.set_ylabel("true")
    ax.set_title(f"Confusion matrix - {name}")
    for i in range(len(class_names)):
        for j in range(len(class_names)):
            ax.text(j, i, f"{int(cm[i, j])}", ha="center", va="center",
                    color="white" if norm[i, j] > 0.5 else "black", fontsize=8)
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    _save(fig, f"confusion_{name}.png")


def plot_feature_importance(best_name):
    # feature importance is only meaningful for tree models; prefer xgboost
    for cand in ("xgboost", "random_forest", best_name):
        path = ds.ML_MODELS / f"model_{cand}.joblib"
        if path.exists():
            model = joblib.load(path)
            if hasattr(model, "feature_importances_"):
                best_name = cand
                break
    else:
        return
    if not hasattr(model, "feature_importances_"):
        return
    pre = joblib.load(pp.PREPROCESSOR_PATH)
    names = list(pre.get_feature_names_out())
    imp = model.feature_importances_
    order = np.argsort(imp)[::-1][:20]
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.barh([names[i] for i in order][::-1], imp[order][::-1], color="#38bdf8")
    ax.set_title(f"Top 20 feature importances - {best_name}")
    _save(fig, "feature_importance.png")


def plot_anomaly():
    data = np.load(pp.PROCESSED_PATH, allow_pickle=True)
    x_test, y_test_bin = data["x_test"], data["y_test_bin"]
    model = joblib.load(an.IFOREST_PATH)
    scores = an.anomaly_scores(model, x_test)
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.hist(scores[y_test_bin == 0], bins=60, alpha=0.6, label="normal", color="#22c55e")
    ax.hist(scores[y_test_bin == 1], bins=60, alpha=0.6, label="attack", color="#ef4444")
    ax.set_title("Isolation Forest anomaly scores (test)")
    ax.set_xlabel("anomaly score (higher = more anomalous)")
    ax.legend()
    _save(fig, "anomaly_scores.png")


def main() -> int:
    if not pp.PROCESSED_PATH.exists():
        print("processed data missing -> running preprocessing")
        pp.prepare()

    print("training supervised models ...")
    out = tr.train_and_evaluate(save=True)
    metrics = json.loads(tr.METRICS_PATH.read_text())
    class_names = metrics["class_names"]

    print("training anomaly detector ...")
    anom = an.train_anomaly(save=True)

    plot_comparison(metrics)
    for name in metrics["models"]:
        plot_confusion(name, metrics["models"][name]["confusion_matrix"], class_names)
    plot_feature_importance(out["best_model"])
    plot_anomaly()

    print("\n==== RESULTS ====")
    print(f"best model (macro-F1): {out['best_model']}")
    for name, m in metrics["models"].items():
        print(f"  {name:20s} acc={m['accuracy']:.4f} macroF1={m['macro_f1']:.4f} "
              f"wF1={m['weighted_f1']:.4f} roc={m['roc_auc_macro_ovr']}")
    print(f"\nIsolation Forest ROC-AUC (normal vs attack): "
          f"{anom['roc_auc_normal_vs_attack']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
