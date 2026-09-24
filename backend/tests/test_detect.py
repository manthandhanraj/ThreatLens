"""API tests for detection, alerts, dashboard and model info.

Detection/dashboard tests skip automatically if trained artifacts are absent.
"""
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

ML = Path(__file__).resolve().parents[2] / "ml_models"
ARTIFACTS = [ML / "preprocessor.joblib", ML / "classifier.joblib",
             ML / "label_encoder.joblib", ML / "isolation_forest.joblib"]
trained = all(p.exists() for p in ARTIFACTS)
needs_models = pytest.mark.skipif(not trained, reason="models not trained")

DOS_EVENT = {
    "source_ip": "10.0.0.5", "protocol_type": "tcp", "service": "private",
    "flag": "S0", "count": 500, "srv_count": 500, "serror_rate": 1.0,
    "same_srv_rate": 1.0, "dst_host_count": 255, "dst_host_serror_rate": 1.0,
}
NORMAL_EVENT = {
    "source_ip": "10.0.0.9", "protocol_type": "tcp", "service": "http",
    "flag": "SF", "src_bytes": 320, "dst_bytes": 1500, "count": 5,
    "srv_count": 5, "serror_rate": 0.0, "same_srv_rate": 1.0, "logged_in": 1,
}


def test_health_ok():
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


@needs_models
def test_detect_valid_schema():
    d = client.post("/api/detect", json=DOS_EVENT).json()
    assert d["threat_type"] in ["normal", "DoS", "Probe", "R2L", "U2R"]
    assert 0 <= d["risk_score"] <= 100
    assert d["risk_level"] in ["LOW", "MEDIUM", "HIGH", "CRITICAL"]
    assert abs(sum(d["per_class"].values()) - 1.0) < 0.05


@needs_models
def test_risk_ordering():
    dos = client.post("/api/detect", json=DOS_EVENT).json()
    normal = client.post("/api/detect", json=NORMAL_EVENT).json()
    assert dos["risk_score"] >= normal["risk_score"]


@needs_models
def test_alerts_persist_and_patch():
    client.post("/api/detect", json=DOS_EVENT)
    alerts = client.get("/api/alerts").json()
    assert len(alerts) >= 1
    aid = alerts[0]["id"]
    assert client.get(f"/api/alerts/{aid}").status_code == 200
    p = client.patch(f"/api/alerts/{aid}", json={"status": "investigating"})
    assert p.status_code == 200 and p.json()["status"] == "investigating"


@needs_models
def test_dashboard_endpoints():
    client.post("/api/detect", json=DOS_EVENT)
    s = client.get("/api/dashboard/stats").json()
    assert s["total_events"] >= 1
    assert 0 <= s["current_risk"] <= 100
    t = client.get("/api/dashboard/threats").json()
    assert "by_type" in t and "by_level" in t
    tl = client.get("/api/dashboard/timeline").json()
    assert isinstance(tl, list)


@needs_models
def test_model_info():
    r = client.get("/api/model/info")
    assert r.status_code == 200 and r.json()["trained"] is True
