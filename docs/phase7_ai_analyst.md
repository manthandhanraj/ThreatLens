# Phase 7 — AI Security Analyst

Turns a raw alert into a natural-language explanation for an analyst, using
ONLY the alert's structured evidence — it cannot invent IPs, counts or facts.

- `GET /api/alerts/{id}/explain` → `{summary, why, recommendation, source}`
- Shown in the alert detail drawer under **AI Security Analyst**.

**Default (zero setup):** a deterministic, evidence-grounded explainer
(`source: "rule-based"`). **Optional LLM:** set `LLM_API_KEY` (+ `LLM_BASE_URL`,
`LLM_MODEL`) in `.env` to route the same structured evidence through an
OpenAI-compatible chat model with a strict "explain, do not invent" prompt;
any failure falls back to the deterministic explainer (`source: "llm"`).

Guardrail: the LLM only ever receives the structured evidence object, never
free text, so it has nothing to hallucinate from.
