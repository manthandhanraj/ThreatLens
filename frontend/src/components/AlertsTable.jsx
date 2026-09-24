import { sev, timeAgo } from "../lib/format";

export default function AlertsTable({ alerts = [], onSelect }) {
  return (
    <div className="overflow-hidden rounded-xl border border-tlborder bg-tlpanel">
      <table className="w-full text-sm">
        <thead className="bg-tlpanel2 text-left text-xs uppercase tracking-wide text-slate-400">
          <tr>
            <th className="px-4 py-2.5">Severity</th>
            <th className="px-4 py-2.5">Threat</th>
            <th className="px-4 py-2.5">Source</th>
            <th className="px-4 py-2.5">Risk</th>
            <th className="px-4 py-2.5">Status</th>
            <th className="px-4 py-2.5">When</th>
          </tr>
        </thead>
        <tbody>
          {alerts.map((a) => {
            const color = sev(a.risk_level).color;
            return (
              <tr
                key={a.id}
                onClick={() => onSelect?.(a.id)}
                className="cursor-pointer border-t border-tlborder/60 hover:bg-tlpanel2"
              >
                <td className="px-4 py-2.5">
                  <span className="rounded px-1.5 py-0.5 text-[10px] font-semibold"
                        style={{ color, backgroundColor: color + "1a" }}>
                    {a.risk_level}
                  </span>
                </td>
                <td className="px-4 py-2.5 font-medium">{a.threat_type}</td>
                <td className="px-4 py-2.5 font-mono text-xs text-slate-400">{a.source_ip || "—"}</td>
                <td className="px-4 py-2.5 tabular-nums">{a.risk_score}</td>
                <td className="px-4 py-2.5 capitalize text-slate-400">{a.status.replace("_", " ")}</td>
                <td className="px-4 py-2.5 text-slate-500">{timeAgo(a.created_at)}</td>
              </tr>
            );
          })}
          {alerts.length === 0 && (
            <tr><td colSpan={6} className="px-4 py-8 text-center text-slate-500">No alerts.</td></tr>
          )}
        </tbody>
      </table>
    </div>
  );
}
