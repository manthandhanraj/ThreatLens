"""AI analyst deterministic explainer tests (no LLM key -> rule-based)."""
from app.services.analyst import explain_alert

ALERT = {
    "threat_type": "DoS", "risk_level": "CRITICAL", "risk_score": 92,
    "confidence": 0.99, "is_anomaly": True, "source_ip": "45.9.2.7",
    "evidence": {"signals": {"num_failed_logins": 0, "serror_rate": 1.0,
                             "rerror_rate": 0, "count": 500}},
}


def test_explanation_shape():
    out = explain_alert(ALERT)
    assert set(["summary", "why", "recommendation", "source"]).issubset(out)
    assert out["source"] == "rule-based"
    # grounded: mentions the real source IP and does not fabricate another
    assert "45.9.2.7" in out["summary"]


def test_normal_recommendation():
    out = explain_alert({"threat_type": "normal", "risk_level": "LOW",
                         "risk_score": 8, "confidence": 0.9, "evidence": {}})
    assert "No action" in out["recommendation"]
