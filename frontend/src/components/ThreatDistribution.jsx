import { Cell, Pie, PieChart, ResponsiveContainer, Tooltip } from "recharts";
import { THREAT_COLORS } from "../lib/format";

export default function ThreatDistribution({ data = [] }) {
  const total = data.reduce((s, d) => s + d.value, 0);
  return (
    <div className="rounded-xl border border-tlborder bg-tlpanel p-4">
      <p className="text-xs uppercase tracking-wide text-slate-400">Threat Distribution</p>
      <div className="relative mt-2 h-52">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie data={data} dataKey="value" nameKey="name" innerRadius={55}
                 outerRadius={80} paddingAngle={2} stroke="none">
              {data.map((d) => (
                <Cell key={d.name} fill={THREAT_COLORS[d.name] || "#64748b"} />
              ))}
            </Pie>
            <Tooltip contentStyle={{ background: "#0d1a2b", border: "1px solid #1d3550", borderRadius: 8, color: "#e5edf5" }} />
          </PieChart>
        </ResponsiveContainer>
        <div className="pointer-events-none absolute inset-0 flex flex-col items-center justify-center">
          <span className="text-2xl font-semibold tabular-nums">{total.toLocaleString()}</span>
          <span className="text-xs text-slate-500">events</span>
        </div>
      </div>
      <div className="mt-2 flex flex-wrap gap-x-4 gap-y-1 text-xs">
        {data.map((d) => (
          <span key={d.name} className="flex items-center gap-1.5 text-slate-300">
            <span className="inline-block h-2 w-2 rounded-full"
                  style={{ backgroundColor: THREAT_COLORS[d.name] || "#64748b" }} />
            {d.name} <span className="text-slate-500">{d.value}</span>
          </span>
        ))}
      </div>
    </div>
  );
}
