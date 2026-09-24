import {
  Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis,
} from "recharts";

export default function TimelineChart({ data = [] }) {
  const rows = data.map((d) => ({ ...d, label: d.time.slice(11, 16) }));
  return (
    <div className="rounded-xl border border-tlborder bg-tlpanel p-4">
      <p className="text-xs uppercase tracking-wide text-slate-400">Threats Over Time (24h)</p>
      <div className="mt-2 h-56">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={rows} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
            <defs>
              <linearGradient id="gThreat" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="#f59e0b" stopOpacity={0.5} />
                <stop offset="100%" stopColor="#f59e0b" stopOpacity={0} />
              </linearGradient>
              <linearGradient id="gCrit" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="#ef4444" stopOpacity={0.5} />
                <stop offset="100%" stopColor="#ef4444" stopOpacity={0} />
              </linearGradient>
            </defs>
            <CartesianGrid stroke="#16304c" strokeDasharray="3 3" vertical={false} />
            <XAxis dataKey="label" stroke="#6b8199" tick={{ fill: "#6b8199", fontSize: 11 }} interval="preserveStartEnd" />
            <YAxis stroke="#6b8199" tick={{ fill: "#6b8199", fontSize: 11 }} allowDecimals={false} />
            <Tooltip contentStyle={{ background: "#0d1a2b", border: "1px solid #1d3550", borderRadius: 8, color: "#e5edf5" }} />
            <Area type="monotone" dataKey="threats" stroke="#f59e0b" fill="url(#gThreat)" strokeWidth={2} name="Threats" />
            <Area type="monotone" dataKey="critical" stroke="#ef4444" fill="url(#gCrit)" strokeWidth={2} name="Critical" />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
