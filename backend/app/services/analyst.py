"""AI Security Analyst — natural-language explanations for alerts.

Default: a deterministic, evidence-grounded explainer that uses ONLY the
structured fields already computed for the alert. It cannot invent evidence.

Optional: if LLM_API_KEY is set, the same structured evidence is sent to an
OpenAI-compatible chat endpoint with a strict "explain, do not invent" prompt;
any failure falls back to the deterministic explainer.
"""
from __future__ import annotations

import json

import httpx

from app.config import settings

_THREAT_NARRATIVE = {
    "DoS": "a denial-of-service pattern — a flood of connections intended to exhaust the target",
    "Probe": "reconnaissance / scanning behaviour — the source is mapping services or ports",
    "R2L": "a remote-to-local intrusion attempt — an unauthorised remote actor trying to gain access",
    "U2R": "a user-to-root escalation attempt — an attempt to gain administrator privileges",
    "normal": "expected, benign activity",
}

_RECOMMEND = {
    "DoS": "Rate-limit or block the source and inspect upstream traffic for a volumetric flood.",
    "Probe": "Review firewall/IDS logs for scan patterns and confirm no ports are needlessly exposed.",
    "R2L": "Audit authentication logs and verify whether the source is an authorised remote user.",
    "U2R": "Isolate the host immediately and check for privilege-escalation and rootkit indicators.",
    "normal": "No action required — retained for baseline and audit.",
}


def _deterministic(alert: dict) -> dict:
    threat = alert.get("threat_type", "normal")
    ev = alert.get("evidence", {}) or {}
    signals = ev.get("signals", {}) or {}
    conf = round(float(alert.get("confidence", 0)) * 100)
    level = alert.get("risk_level", "LOW")
    score = alert.get("risk_score", 0)

    why_bits = []
    if signals.get("num_failed_logins"):
        why_bits.append(f"{signals['num_failed_logins']} failed login attempt(s)")
    if float(signals.get("serror_rate", 0) or 0) > 0.5:
        why_bits.append("a high rate of half-open (SYN) connection errors")
    if float(signals.get("rerror_rate", 0) or 0) > 0.5:
        why_bits.append("a high rate of rejected connections")
    if float(signals.get("count", 0) or 0) > 100:
        why_bits.append(f"an unusually high connection volume ({signals.get('count')})")
    if alert.get("is_anomaly"):
        why_bits.append("behaviour that deviates from the learned normal baseline")
    if not why_bits:
        why_bits.append(f"the classifier's {conf}% confidence in this category")

    summary = (
        f"{level} risk ({score}/100): the detection engine identified "
        f"{_THREAT_NARRATIVE.get(threat, 'suspicious activity')}"
        + (f" from {alert['source_ip']}" if alert.get("source_ip") else "") + "."
    )
    why = (
        "This was flagged because of " + ", ".join(why_bits[:-1])
        + (", and " if len(why_bits) > 1 else "") + why_bits[-1]
        + f". Classifier confidence was {conf}% and the risk engine combined "
        f"threat severity, anomaly score and behavioural signals into a "
        f"{score}/100 score."
    )
    return {
        "summary": summary,
        "why": why,
        "recommendation": _RECOMMEND.get(threat, _RECOMMEND["normal"]),
        "source": "rule-based",
    }


def _llm(alert: dict) -> dict | None:
    if not settings.llm_api_key:
        return None
    payload = {
        "threat_type": alert.get("threat_type"),
        "risk_level": alert.get("risk_level"),
        "risk_score": alert.get("risk_score"),
        "confidence": alert.get("confidence"),
        "is_anomaly": alert.get("is_anomaly"),
        "source_ip": alert.get("source_ip"),
        "evidence": alert.get("evidence"),
    }
    system = (
        "You are a SOC security analyst. Explain this alert for another analyst "
        "in 3-4 sentences. Use ONLY the structured data provided — never invent "
        "IPs, counts, or facts not present. Then give one recommended "
        "investigation step. Return JSON with keys: summary, why, recommendation."
    )
    try:
        r = httpx.post(
            f"{settings.llm_base_url}/chat/completions",
            headers={"Authorization": f"Bearer {settings.llm_api_key}"},
            json={
                "model": settings.llm_model,
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": json.dumps(payload)},
                ],
                "temperature": 0.2,
                "response_format": {"type": "json_object"},
            },
            timeout=20,
        )
        r.raise_for_status()
        content = r.json()["choices"][0]["message"]["content"]
        data = json.loads(content)
        data["source"] = "llm"
        return data
    except Exception:
        return None


def explain_alert(alert: dict) -> dict:
    return _llm(alert) or _deterministic(alert)
