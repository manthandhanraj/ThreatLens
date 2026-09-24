import { sev, timeAgo } from "../lib/format";

export default function ThreatFeed({ alerts = [], onSelect }) {
  return (
    <div className="rounded-xl border border-tlborder bg-tlpanel p-4">
      <div className="flex items-center justify-between">
        <p className="text-xs uppercase tracking-wide text-slate-400">Live Monitoring</p>
        <span className="flex items-center gap-1.5 text-xs text-low">
          <span className="live-dot inline-block h-2 w-2 rounded-full bg-low" /> live
        </span>
      </div>
      <div className="mt-2 max-h-[420px] space-y-1 overflow-y-auto pr-1">
        {alerts.map((a) => {
          const color = sev(a.risk_level).color;
          return (
            <button
              key={a.id}
              onClick={() => onSelect?.(a.id)}
              className="flex w-full items-center gap-3 rounded-lg border border-transparent px-2 py-2 text-left text-sm hover:border-tlborder hover:bg-tlpanel2"
            >
              <span className="w-16 shrink-0 rounded px-1.5 py-0.5 text-center text-[10px] font-semibold"
                    style={{ color, backgroundColor: color + "1a" }}>
                {a.risk_level}
              </span>
              <span className="w-14 shrink-0 font-medium">{a.threat_type}</span>
              <span className="flex-1 truncate font-mono text-xs text-slate-400">
                {a.source_ip || "—"}
              </span>
              <span className="shrink-0 tabular-nums text-slate-500">{a.risk_score}</span>
              <span className="w-14 shrink-0 text-right text-xs text-slate-500">
                {timeAgo(a.created_at)}
              </span>
            </button>
          );
        })}
        {alerts.length === 0 && (
          <p className="py-6 text-center text-sm text-slate-500">No events yet — run a simulation.</p>
        )}
      </div>
    </div>
  );
}
