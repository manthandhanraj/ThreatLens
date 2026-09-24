import { useEffect, useState } from "react";
import { X, Sparkles } from "lucide-react";
import { getAlert, getExplain, updateAlert } from "../api/threatlens";
import { sev, timeAgo } from "../lib/format";

const STATUSES = ["open", "investigating", "resolved", "false_positive"];

export default function AlertDetail({ alertId, onClose, onChanged }) {
  const [a, setA] = useState(null);
  const [ai, setAi] = useState(null);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    let ok = true;
    setA(null); setAi(null);
    if (alertId) {
      getAlert(alertId).then((d) => ok && setA(d));
      getExplain(alertId).then((d) => ok && setAi(d)).catch(() => {});
    }
    return () => { ok = false; };
  }, [alertId]);

  if (!alertId) return null;
  const color = a ? sev(a.risk_level).color : "#38bdf8";

  const setStatus = async (s) => {
    setSaving(true);
    try {
      const updated = await updateAlert(alertId, s);
      setA(updated);
      onChanged?.();
    } catch {
      /* ignore (e.g. needs auth) */
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="fixed inset-0 z-40 flex justify-end bg-black/50" onClick={onClose}>
      <div className="h-full w-full max-w-md overflow-y-auto border-l border-tlborder bg-tlpanel p-5"
           onClick={(e) => e.stopPropagation()}>
        <div className="flex items-start justify-between">
          <div>
            <span className="rounded px-2 py-0.5 text-xs font-semibold"
                  style={{ color, backgroundColor: color + "1a" }}>{a?.risk_level}</span>
            <h2 className="mt-2 text-lg font-semibold">{a?.threat_type} detected</h2>
            <p className="text-xs text-slate-500">{a ? `${a.id} · ${timeAgo(a.created_at)}` : "loading…"}</p>
          </div>
          <button onClick={onClose} className="rounded p-1 text-slate-400 hover:bg-tlpanel2"><X size={18} /></button>
        </div>

        {a && (
          <>
            <div className="mt-4 grid grid-cols-2 gap-3 text-sm">
              <Info label="Risk score" value={a.risk_score} />
              <Info label="Confidence" value={`${Math.round(a.confidence * 100)}%`} />
              <Info label="Anomaly" value={a.is_anomaly ? "Yes" : "No"} />
              <Info label="Source IP" value={a.source_ip || "—"} mono />
            </div>

            <div className="mt-5 rounded-lg border border-tlcyan/30 bg-tlcyan/5 p-3">
              <p className="flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wide text-tlcyan">
                <Sparkles size={13} /> AI Security Analyst
                {ai?.source === "llm" && <span className="ml-1 text-[10px] text-slate-500">(LLM)</span>}
              </p>
              {ai ? (
                <div className="mt-2 space-y-2 text-sm text-slate-200">
                  <p>{ai.summary}</p>
                  <p className="text-slate-400">{ai.why}</p>
                  <p><span className="text-slate-500">Recommended: </span>{ai.recommendation}</p>
                </div>
              ) : (
                <p className="mt-2 text-sm text-slate-500">Generating explanation…</p>
              )}
            </div>

            <p className="mt-4 text-xs uppercase tracking-wide text-slate-400">Why it was flagged</p>
            <div className="mt-2 space-y-1.5 rounded-lg border border-tlborder bg-tlpanel2 p-3 text-sm">
              <Row k="Threat severity base" v={a.evidence?.severity_base} />
              <Row k="Base component" v={a.evidence?.base_component} />
              <Row k="Anomaly (normalised)" v={a.evidence?.anomaly_normalized} />
              <Row k="Behavioural" v={a.evidence?.behavioural} />
            </div>

            {a.evidence?.signals && (
              <>
                <p className="mt-4 text-xs uppercase tracking-wide text-slate-400">Evidence signals</p>
                <div className="mt-2 space-y-1.5 rounded-lg border border-tlborder bg-tlpanel2 p-3 text-sm">
                  <Row k="Failed logins" v={a.evidence.signals.num_failed_logins} />
                  <Row k="SYN error rate" v={a.evidence.signals.serror_rate} />
                  <Row k="REJ error rate" v={a.evidence.signals.rerror_rate} />
                  <Row k="Connection count" v={a.evidence.signals.count} />
                </div>
              </>
            )}

            <p className="mt-5 text-xs uppercase tracking-wide text-slate-400">Status</p>
            <div className="mt-2 flex flex-wrap gap-2">
              {STATUSES.map((s) => (
                <button key={s} disabled={saving} onClick={() => setStatus(s)}
                  className={`rounded-lg border px-3 py-1.5 text-xs capitalize transition ${
                    a.status === s ? "border-tlcyan bg-tlcyan/15 text-tlcyan"
                                   : "border-tlborder text-slate-400 hover:text-slate-200"}`}>
                  {s.replace("_", " ")}
                </button>
              ))}
            </div>
          </>
        )}
      </div>
    </div>
  );
}

function Info({ label, value, mono }) {
  return (
    <div className="rounded-lg border border-tlborder bg-tlpanel2 p-2.5">
      <p className="text-[11px] text-slate-500">{label}</p>
      <p className={`text-sm ${mono ? "font-mono" : ""}`}>{value}</p>
    </div>
  );
}
function Row({ k, v }) {
  return (
    <div className="flex justify-between">
      <span className="text-slate-400">{k}</span>
      <span className="tabular-nums text-slate-200">{String(v ?? "—")}</span>
    </div>
  );
}
