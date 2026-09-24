import { useEffect, useState } from "react";
import { LayoutDashboard, ShieldAlert, Cpu, LogOut } from "lucide-react";
import ThreatLensLogo from "./ThreatLensLogo";
import { clockUTC } from "../lib/format";

const TABS = [
  { id: "dashboard", label: "Dashboard", icon: LayoutDashboard },
  { id: "alerts", label: "Alerts", icon: ShieldAlert },
  { id: "models", label: "Models", icon: Cpu },
];

export default function TopBar({ active, onChange, connected, user, onLogout }) {
  const [now, setNow] = useState(clockUTC());
  useEffect(() => {
    const t = setInterval(() => setNow(clockUTC()), 1000);
    return () => clearInterval(t);
  }, []);

  return (
    <header className="flex items-center gap-6 border-b border-tlborder bg-tlpanel/70 px-5 py-3 backdrop-blur">
      <ThreatLensLogo size={30} />
      <nav className="flex items-center gap-1">
        {TABS.map((t) => {
          const Icon = t.icon;
          const on = active === t.id;
          return (
            <button key={t.id} onClick={() => onChange(t.id)}
              className={`flex items-center gap-2 rounded-lg px-3 py-1.5 text-sm transition ${
                on ? "bg-tlcyan/15 text-tlcyan" : "text-slate-400 hover:text-slate-200"}`}>
              <Icon size={16} />{t.label}
            </button>
          );
        })}
      </nav>
      <div className="ml-auto flex items-center gap-4 text-xs text-slate-400">
        <span className="flex items-center gap-2">
          <span className={`live-dot inline-block h-2 w-2 rounded-full ${connected ? "bg-low" : "bg-crit"}`} />
          {connected ? "System monitoring" : "Backend offline"}
        </span>
        <span className="tabular-nums text-slate-300">{now}</span>
        {user && (
          <span className="flex items-center gap-2 border-l border-tlborder pl-4">
            <span className="text-slate-300">{user.name} · {user.role}</span>
            <button onClick={onLogout} className="rounded p-1 hover:bg-tlpanel2" title="Sign out">
              <LogOut size={15} />
            </button>
          </span>
        )}
      </div>
    </header>
  );
}
