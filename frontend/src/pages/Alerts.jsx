import { useCallback, useEffect, useState } from "react";
import AlertsTable from "../components/AlertsTable";
import { getAlerts } from "../api/threatlens";

const LEVELS = ["", "CRITICAL", "HIGH", "MEDIUM", "LOW"];
const STATUSES = ["", "open", "investigating", "resolved", "false_positive"];

export default function Alerts({ refreshKey, onSelect }) {
  const [alerts, setAlerts] = useState([]);
  const [level, setLevel] = useState("");
  const [status, setStatus] = useState("");

  const load = useCallback(() => {
    const params = { limit: 200 };
    if (level) params.level = level;
    if (status) params.status = status;
    getAlerts(params).then(setAlerts).catch(() => {});
  }, [level, status]);

  useEffect(() => { load(); }, [load, refreshKey]);

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center gap-3">
        <h1 className="text-lg font-semibold">Alerts</h1>
        <div className="ml-auto flex items-center gap-2 text-sm">
          <Select value={level} onChange={setLevel} options={LEVELS} placeholder="All severities" />
          <Select value={status} onChange={setStatus} options={STATUSES} placeholder="All statuses" />
        </div>
      </div>
      <AlertsTable alerts={alerts} onSelect={onSelect} />
    </div>
  );
}

function Select({ value, onChange, options, placeholder }) {
  return (
    <select
      value={value}
      onChange={(e) => onChange(e.target.value)}
      className="rounded-lg border border-tlborder bg-tlpanel px-3 py-1.5 text-slate-300 outline-none"
    >
      {options.map((o) => (
        <option key={o} value={o}>{o ? o.replace("_", " ") : placeholder}</option>
      ))}
    </select>
  );
}
