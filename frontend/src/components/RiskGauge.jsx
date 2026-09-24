import { sev } from "../lib/format";

export default function RiskGauge({ score = 0, level = "LOW", critical = 0, high = 0 }) {
  const r = 54;
  const c = 2 * Math.PI * r;
  const pct = Math.max(0, Math.min(100, score)) / 100;
  const color = sev(level).color;

  return (
    <div className="rounded-xl border border-tlborder bg-tlpanel p-4">
      <p className="text-xs uppercase tracking-wide text-slate-400">Security Risk Score</p>
      <div className="mt-2 flex items-center gap-4">
        <svg width="140" height="140" viewBox="0 0 140 140">
          <circle cx="70" cy="70" r={r} fill="none" stroke="#16304c" strokeWidth="12" />
          <circle
            cx="70" cy="70" r={r} fill="none" stroke={color} strokeWidth="12"
            strokeLinecap="round" strokeDasharray={c}
            strokeDashoffset={c * (1 - pct)}
            transform="rotate(-90 70 70)"
          />
          <text x="70" y="66" textAnchor="middle" fontSize="30" fontWeight="700" fill="#eaf1f8">
            {score}
          </text>
          <text x="70" y="86" textAnchor="middle" fontSize="11" fill={color}>
            {level}
          </text>
        </svg>
        <div className="space-y-2 text-sm">
          <div className="flex items-center gap-2">
            <span className="inline-block h-2.5 w-2.5 rounded-full bg-crit" />
            <span className="text-slate-300">Critical</span>
            <span className="ml-auto font-semibold tabular-nums">{critical}</span>
          </div>
          <div className="flex items-center gap-2">
            <span className="inline-block h-2.5 w-2.5 rounded-full bg-high" />
            <span className="text-slate-300">High</span>
            <span className="ml-auto font-semibold tabular-nums">{high}</span>
          </div>
        </div>
      </div>
    </div>
  );
}
