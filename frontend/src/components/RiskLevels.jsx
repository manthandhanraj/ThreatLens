import { sev } from "../lib/format";

export default function RiskLevels({ data = [] }) {
  const max = Math.max(1, ...data.map((d) => d.value));
  return (
    <div className="rounded-xl border border-tlborder bg-tlpanel p-4">
      <p className="text-xs uppercase tracking-wide text-slate-400">Risk Distribution</p>
      <div className="mt-3 space-y-2.5">
        {data.map((d) => {
          const color = sev(d.name).color;
          return (
            <div key={d.name} className="flex items-center gap-3 text-sm">
              <span className="w-16 text-slate-300">{sev(d.name).label}</span>
              <div className="h-2.5 flex-1 rounded-full bg-tlpanel2">
                <div className="h-2.5 rounded-full"
                     style={{ width: `${(d.value / max) * 100}%`, backgroundColor: color }} />
              </div>
              <span className="w-10 text-right tabular-nums text-slate-300">{d.value}</span>
            </div>
          );
        })}
      </div>
    </div>
  );
}
