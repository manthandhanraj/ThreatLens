"""NSL-KDD dataset definitions and loaders.

Central place for column names, the attack -> category mapping, and helpers
to load the raw NSL-KDD files into labelled DataFrames. Kept separate so the
same definitions are reused by preprocessing, EDA, training and the API.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DATA_RAW = PROJECT_ROOT / "data" / "raw"
DATA_PROCESSED = PROJECT_ROOT / "data" / "processed"
ML_MODELS = PROJECT_ROOT / "ml_models"

TRAIN_FILE = DATA_RAW / "KDDTrain+.txt"
TEST_FILE = DATA_RAW / "KDDTest+.txt"

# 41 features + label + difficulty (the last column in NSL-KDD files)
COLUMNS = [
    "duration", "protocol_type", "service", "flag", "src_bytes", "dst_bytes",
    "land", "wrong_fragment", "urgent", "hot", "num_failed_logins", "logged_in",
    "num_compromised", "root_shell", "su_attempted", "num_root",
    "num_file_creations", "num_shells", "num_access_files", "num_outbound_cmds",
    "is_host_login", "is_guest_login", "count", "srv_count", "serror_rate",
    "srv_serror_rate", "rerror_rate", "srv_rerror_rate", "same_srv_rate",
    "diff_srv_rate", "srv_diff_host_rate", "dst_host_count", "dst_host_srv_count",
    "dst_host_same_srv_rate", "dst_host_diff_srv_rate",
    "dst_host_same_src_port_rate", "dst_host_srv_diff_host_rate",
    "dst_host_serror_rate", "dst_host_srv_serror_rate", "dst_host_rerror_rate",
    "dst_host_srv_rerror_rate", "label", "difficulty",
]

CATEGORICAL_COLS = ["protocol_type", "service", "flag"]

# Constant in NSL-KDD (all zeros) -> carries no signal, dropped as a feature.
CONSTANT_COLS = ["num_outbound_cmds"]

# Columns that are not model features.
NON_FEATURE_COLS = ["label", "difficulty"]

# Map each raw attack label to one of five categories.
ATTACK_CATEGORY = {
    "normal": "normal",
    # DoS
    "apache2": "DoS", "back": "DoS", "land": "DoS", "mailbomb": "DoS",
    "neptune": "DoS", "pod": "DoS", "processtable": "DoS", "smurf": "DoS",
    "teardrop": "DoS", "udpstorm": "DoS", "worm": "DoS",
    # Probe
    "ipsweep": "Probe", "mscan": "Probe", "nmap": "Probe", "portsweep": "Probe",
    "saint": "Probe", "satan": "Probe",
    # R2L
    "ftp_write": "R2L", "guess_passwd": "R2L", "httptunnel": "R2L", "imap": "R2L",
    "multihop": "R2L", "named": "R2L", "phf": "R2L", "sendmail": "R2L",
    "snmpgetattack": "R2L", "snmpguess": "R2L", "spy": "R2L",
    "warezclient": "R2L", "warezmaster": "R2L", "xlock": "R2L", "xsnoop": "R2L",
    # U2R
    "buffer_overflow": "U2R", "loadmodule": "U2R", "perl": "U2R", "ps": "U2R",
    "rootkit": "U2R", "sqlattack": "U2R", "xterm": "U2R",
}

CATEGORIES = ["normal", "DoS", "Probe", "R2L", "U2R"]


def load_raw(path: Path) -> pd.DataFrame:
    """Load an NSL-KDD file, applying the standard column names."""
    return pd.read_csv(path, names=COLUMNS)


def attach_labels(df: pd.DataFrame) -> pd.DataFrame:
    """Add multiclass `attack_category` and `binary_label` columns."""
    out = df.copy()
    out["attack_category"] = out["label"].map(ATTACK_CATEGORY).fillna("unknown")
    out["binary_label"] = (out["label"] != "normal").astype(int)
    return out


def feature_columns() -> list[str]:
    """Model feature columns (raw NSL-KDD features minus non-features/constants)."""
    return [c for c in COLUMNS if c not in NON_FEATURE_COLS + CONSTANT_COLS]
