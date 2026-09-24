"""Exploratory data analysis for NSL-KDD -> saves plots to docs/eda/.

Usage:  python scripts/run_eda.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from app.ml import dataset as ds

OUT = ROOT / "docs" / "eda"


def _save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(OUT / name, dpi=120)
    plt.close(fig)
    print(f"saved docs/eda/{name}")


def main() -> int:
    train = ds.attach_labels(ds.load_raw(ds.TRAIN_FILE))

    cat_counts = train["attack_category"].value_counts().reindex(ds.CATEGORIES)
    fig, ax = plt.subplots(figsize=(7, 4))
    cat_counts.plot(kind="bar", ax=ax, color="#38bdf8")
    ax.set_title("NSL-KDD train: attack category distribution")
    ax.set_ylabel("records (log scale)")
    ax.set_yscale("log")
    _save(fig, "class_distribution.png")

    bin_counts = train["binary_label"].map({0: "normal", 1: "attack"}).value_counts()
    fig, ax = plt.subplots(figsize=(5, 4))
    bin_counts.plot(kind="bar", ax=ax, color=["#22c55e", "#ef4444"])
    ax.set_title("Normal vs attack")
    ax.set_ylabel("records")
    _save(fig, "binary_distribution.png")

    proto = train["protocol_type"].value_counts()
    fig, ax = plt.subplots(figsize=(5, 4))
    proto.plot(kind="bar", ax=ax, color="#818cf8")
    ax.set_title("Protocol type distribution")
    ax.set_ylabel("records")
    _save(fig, "protocol_distribution.png")

    services = train["service"].value_counts().head(15)
    fig, ax = plt.subplots(figsize=(8, 4))
    services.plot(kind="bar", ax=ax, color="#f59e0b")
    ax.set_title("Top 15 services")
    ax.set_ylabel("records")
    _save(fig, "top_services.png")

    ct = train.groupby(["protocol_type", "attack_category"]).size().unstack(fill_value=0)
    ct = ct.reindex(columns=ds.CATEGORIES, fill_value=0)
    fig, ax = plt.subplots(figsize=(7, 4))
    ct.plot(kind="bar", stacked=True, ax=ax,
            color=["#22c55e", "#ef4444", "#f59e0b", "#8b5cf6", "#06b6d4"])
    ax.set_title("Attack category by protocol")
    ax.set_ylabel("records")
    _save(fig, "category_by_protocol.png")

    numeric = train[ds.feature_columns()].select_dtypes("number")
    corr = numeric.corr()
    fig, ax = plt.subplots(figsize=(11, 9))
    im = ax.imshow(corr, cmap="coolwarm", vmin=-1, vmax=1)
    ax.set_xticks(range(len(corr))); ax.set_yticks(range(len(corr)))
    ax.set_xticklabels(corr.columns, rotation=90, fontsize=6)
    ax.set_yticklabels(corr.columns, fontsize=6)
    ax.set_title("Numeric feature correlation")
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    _save(fig, "correlation_heatmap.png")

    print("\nsummary:")
    print(f"  train records : {len(train)}")
    print(f"  categories    : {dict(cat_counts)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
