"""Unit tests for the risk-scoring engine (no DB/model needed)."""
from app.services.risk import behavioural_score, compute_risk, level_for


def test_bands():
    assert level_for(10) == "LOW"
    assert level_for(45) == "MEDIUM"
    assert level_for(70) == "HIGH"
    assert level_for(95) == "CRITICAL"


def test_scores_bounded():
    r = compute_risk("DoS", 1.0, 0.6, {"serror_rate": 1.0, "count": 500})
    assert 0 <= r["risk_score"] <= 100
    assert r["risk_level"] in ["LOW", "MEDIUM", "HIGH", "CRITICAL"]


def test_dos_outranks_normal():
    dos = compute_risk("DoS", 0.98, 0.6,
                       {"serror_rate": 1.0, "count": 500, "num_failed_logins": 3})
    normal = compute_risk("normal", 0.98, 0.3, {"count": 4})
    assert dos["risk_score"] > normal["risk_score"]
    assert normal["risk_level"] in ("LOW", "MEDIUM")


def test_behavioural_signals_increase_score():
    low = behavioural_score({"count": 2})
    high = behavioural_score({"num_failed_logins": 5, "serror_rate": 1.0, "count": 500})
    assert high > low
