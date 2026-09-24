import { useCallback, useEffect, useState } from "react";
import { Activity, ShieldAlert, AlertOctagon, Flame, Radar } from "lucide-react";
import StatCard from "../components/StatCard";
import RiskGauge from "../components/RiskGauge";
import ThreatDistribution from "../components/ThreatDistribution";
import RiskLevels from "../components/RiskLevels";
import TimelineChart from "../components/TimelineChart";
import TopSources from "../components/TopSources";
import ThreatFeed from "../components/ThreatFeed";
import SimulateButton from "../components/SimulateButton";
import { fmt } from "../lib/format";
import { getAlerts, getStats, getThreats, getTimeline } from "../api/threatlens";

export default function Dashboard({ refreshKey, onSelect, onRefresh }) {
  const [stats, setStats] = useState(null);
  const [threats, setThreats] = useState({ by_type: [], by_level: [], top_sources: [] });
  const [timeline, setTimeline] = useState([]);
  const [alerts, setAlerts] = useState([]);

  const load = useCallback(() => {
    getStats().then(setStats).catch(() => {});
    getThreats().then(setThreats).catch(() => {});
    getTimeline().then(setTimeline).catch(() => {});
    getAlerts({ limit: 16 }).then(setAlerts).catch(() => {});
  }, []);

  useEffect(() => {
    load();
    const t = setInterval(load, 6000);
    return () => clearInterval(t);
  }, [load, refreshKey]);

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-lg font-semibold">Security Operations Overview</h1>
          <p className="text-xs text-slate-500">Real-time threat detection & risk monitoring</p>
        </div>
        <SimulateButton onDone={onRefresh} />
      </div>

      <div className="grid grid-cols-12 gap-4">
        <div className="col-span-12 space-y-4 lg:col-span-8">
          <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
            <StatCard label="Total Events" value={fmt(stats?.total_events)} icon={Activity} accent="#38bdf8" />
            <StatCard label="Threats" value={fmt(stats?.threats_detected)} icon={ShieldAlert} accent="#f59e0b" />
            <StatCard label="Critical" value={fmt(stats?.critical_alerts)} icon={Flame} accent="#ef4444" />
            <StatCard label="Anomalies" value={fmt(stats?.anomalies)} icon={Radar} accent="#8b5cf6" />
          </div>
          <TimelineChart data={timeline} />
          <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
            <ThreatDistribution data={threats.by_type} />
            <RiskLevels data={threats.by_level} />
          </div>
        </div>

        <div className="col-span-12 space-y-4 lg:col-span-4">
          <RiskGauge
            score={stats?.current_risk ?? 0}
            level={stats?.current_risk_level ?? "LOW"}
            critical={stats?.critical_alerts ?? 0}
            high={stats?.high_alerts ?? 0}
          />
          <ThreatFeed alerts={alerts} onSelect={onSelect} />
          <TopSources data={threats.top_sources} />
        </div>
      </div>
    </div>
  );
}
