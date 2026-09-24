export const SEVERITY = {
  CRITICAL: { color: "#ef4444", label: "Critical" },
  HIGH: { color: "#f59e0b", label: "High" },
  MEDIUM: { color: "#eab308", label: "Medium" },
  LOW: { color: "#22c55e", label: "Low" },
};

export const THREAT_COLORS = {
  DoS: "#ef4444",
  Probe: "#f59e0b",
  R2L: "#8b5cf6",
  U2R: "#ec4899",
  normal: "#22c55e",
};

export const sev = (level) => SEVERITY[level] || SEVERITY.LOW;

export const fmt = (n) => (n ?? 0).toLocaleString();

export function timeAgo(iso) {
  if (!iso) return "";
  const s = Math.max(0, (Date.now() - new Date(iso).getTime()) / 1000);
  if (s < 60) return `${Math.floor(s)}s ago`;
  if (s < 3600) return `${Math.floor(s / 60)}m ago`;
  if (s < 86400) return `${Math.floor(s / 3600)}h ago`;
  return `${Math.floor(s / 86400)}d ago`;
}

export function clockUTC(d = new Date()) {
  return d.toISOString().slice(11, 19) + " UTC";
}
