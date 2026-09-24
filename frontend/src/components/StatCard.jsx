export default function StatCard({ label, value, sub, accent = "#38bdf8", icon: Icon }) {
  return (
    <div className="rounded-xl border border-tlborder bg-tlpanel p-4">
      <div className="flex items-start justify-between">
        <div>
          <p className="text-xs uppercase tracking-wide text-slate-400">{label}</p>
          <p className="mt-1 text-2xl font-semibold tabular-nums" style={{ color: accent }}>
            {value}
          </p>
          {sub && <p className="mt-0.5 text-xs text-slate-500">{sub}</p>}
        </div>
        {Icon && (
          <span className="rounded-lg p-2" style={{ backgroundColor: accent + "1a" }}>
            <Icon size={18} style={{ color: accent }} />
          </span>
        )}
      </div>
    </div>
  );
}
