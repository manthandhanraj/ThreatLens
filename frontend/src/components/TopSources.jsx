import { Server } from "lucide-react";

export default function TopSources({ data = [] }) {
  const max = Math.max(1, ...data.map((d) => d.count));
  return (
    <div className="rounded-xl border border-tlborder bg-tlpanel p-4">
      <p className="text-xs uppercase tracking-wide text-slate-400">Top Suspicious Sources</p>
      <div className="mt-3 space-y-2.5">
        {data.length === 0 && <p className="text-sm text-slate-500">No suspicious sources yet.</p>}
        {data.map((d) => (
          <div key={d.source_ip} className="flex items-center gap-3 text-sm">
            <Server size={14} className="text-slate-500" />
            <span className="w-32 truncate font-mono text-slate-300">{d.source_ip}</span>
            <div className="h-2 flex-1 rounded-full bg-tlpanel2">
              <div className="h-2 rounded-full bg-tlcyan"
                   style={{ width: `${(d.count / max) * 100}%` }} />
            </div>
            <span className="w-8 text-right tabular-nums text-slate-400">{d.count}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
