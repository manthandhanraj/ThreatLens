import { useState } from "react";
import { Play, Loader2 } from "lucide-react";
import { detectBatch } from "../api/threatlens";

const SERVICES = ["http", "private", "ftp", "smtp", "telnet", "domain_u", "eco_i"];
const FLAGS = ["SF", "S0", "REJ", "RSTO", "RSTR"];
const IPS = ["45.9.2.7", "185.220.101.4", "103.75.190.22", "10.0.0.9", "192.168.1.22"];

function randomEvent() {
  const attackish = Math.random() < 0.55;
  const flag = attackish ? (Math.random() < 0.5 ? "S0" : "REJ") : "SF";
  return {
    source_ip: IPS[Math.floor(Math.random() * IPS.length)],
    protocol_type: Math.random() < 0.8 ? "tcp" : "udp",
    service: SERVICES[Math.floor(Math.random() * SERVICES.length)],
    flag,
    src_bytes: Math.floor(Math.random() * 2000),
    dst_bytes: Math.floor(Math.random() * 3000),
    count: attackish ? 100 + Math.floor(Math.random() * 400) : Math.floor(Math.random() * 20),
    srv_count: attackish ? 100 + Math.floor(Math.random() * 400) : Math.floor(Math.random() * 20),
    serror_rate: flag === "S0" ? 1.0 : 0,
    rerror_rate: flag === "REJ" ? 1.0 : 0,
    same_srv_rate: attackish ? 1.0 : Math.random(),
    num_failed_logins: attackish && Math.random() < 0.4 ? Math.floor(Math.random() * 6) : 0,
    logged_in: attackish ? 0 : 1,
    dst_host_count: Math.floor(Math.random() * 255),
    dst_host_srv_count: Math.floor(Math.random() * 255),
    dst_host_serror_rate: flag === "S0" ? 1.0 : 0,
  };
}

export default function SimulateButton({ onDone, count = 12 }) {
  const [loading, setLoading] = useState(false);
  const run = async () => {
    setLoading(true);
    try {
      const events = Array.from({ length: count }, randomEvent);
      await detectBatch(events);
      onDone?.();
    } finally {
      setLoading(false);
    }
  };
  return (
    <button
      onClick={run}
      disabled={loading}
      className="flex items-center gap-2 rounded-lg bg-tlcyan px-3 py-1.5 text-sm font-medium text-tlnavy transition hover:bg-tlcyanb disabled:opacity-60"
    >
      {loading ? <Loader2 size={16} className="animate-spin" /> : <Play size={16} />}
      {loading ? "Simulating…" : "Run simulation"}
    </button>
  );
}
