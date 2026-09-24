"""Preprocessing pipeline for NSL-KDD.

Builds a single scikit-learn ColumnTransformer that one-hot encodes the
categorical columns and standard-scales the numeric ones. The SAME fitted
object is saved to disk and reused at inference time by the API, so training
and serving preprocessing can never drift apart.
"""
from __future__ import annotations

import json

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from app.ml import dataset as ds

PREPROCESSOR_PATH = ds.ML_MODELS / "preprocessor.joblib"
METADATA_PATH = ds.ML_MODELS / "metadata.json"
PROCESSED_PATH = ds.DATA_PROCESSED / "nsl_kdd_processed.npz"


def build_preprocessor() -> ColumnTransformer:
    numeric = [c for c in ds.feature_columns() if c not in ds.CATEGORICAL_COLS]
    categorical = ds.CATEGORICAL_COLS
    return ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), numeric),
            ("cat", OneHotEncoder(handle_unknown="ignore"), categorical),
        ],
        remainder="drop",
    )


def prepare(save: bool = True) -> dict:
    """Load train/test, fit the preprocessor on train, transform both, save."""
    ds.ML_MODELS.mkdir(parents=True, exist_ok=True)
    ds.DATA_PROCESSED.mkdir(parents=True, exist_ok=True)

    train = ds.attach_labels(ds.load_raw(ds.TRAIN_FILE))
    test = ds.attach_labels(ds.load_raw(ds.TEST_FILE))

    feats = ds.feature_columns()
    x_train_df, x_test_df = train[feats], test[feats]

    pre = build_preprocessor()
    x_train = pre.fit_transform(x_train_df)
    x_test = pre.transform(x_test_df)
    if hasattr(x_train, "toarray"):
        x_train, x_test = x_train.toarray(), x_test.toarray()

    y_train_multi = train["attack_category"].to_numpy()
    y_test_multi = test["attack_category"].to_numpy()
    y_train_bin = train["binary_label"].to_numpy()
    y_test_bin = test["binary_label"].to_numpy()

    feature_names = list(pre.get_feature_names_out())

    if save:
        joblib.dump(pre, PREPROCESSOR_PATH)
        np.savez_compressed(
            PROCESSED_PATH,
            x_train=x_train, x_test=x_test,
            y_train_multi=y_train_multi, y_test_multi=y_test_multi,
            y_train_bin=y_train_bin, y_test_bin=y_test_bin,
        )
        metadata = {
            "n_features_in": len(feats),
            "n_features_out": len(feature_names),
            "feature_columns": feats,
            "categorical_cols": ds.CATEGORICAL_COLS,
            "categories": ds.CATEGORIES,
            "train_shape": list(x_train.shape),
            "test_shape": list(x_test.shape),
            "train_class_counts": _counts(y_train_multi),
            "test_class_counts": _counts(y_test_multi),
        }
        METADATA_PATH.write_text(json.dumps(metadata, indent=2))

    return {
        "train_shape": x_train.shape,
        "test_shape": x_test.shape,
        "n_features_out": len(feature_names),
        "train_class_counts": _counts(y_train_multi),
        "test_class_counts": _counts(y_test_multi),
    }


def _counts(arr) -> dict:
    values, counts = np.unique(arr, return_counts=True)
    return {str(v): int(c) for v, c in zip(values, counts)}


if __name__ == "__main__":
    summary = prepare()
    print(json.dumps(summary, indent=2, default=str))
