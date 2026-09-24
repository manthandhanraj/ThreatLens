import { useState } from "react";
import ThreatLensLogo from "../components/ThreatLensLogo";
import { login } from "../api/auth";

export default function Login({ onLogin }) {
  const [email, setEmail] = useState("admin@threatlens.local");
  const [password, setPassword] = useState("threatlens");
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);

  const submit = async () => {
    setBusy(true); setErr("");
    try {
      await login(email, password);
      onLogin();
    } catch {
      setErr("Invalid email or password");
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center p-4">
      <div className="w-full max-w-sm rounded-2xl border border-tlborder bg-tlpanel p-6">
        <div className="flex justify-center"><ThreatLensLogo size={44} layout="vertical" /></div>
        <p className="mt-4 text-center text-xs uppercase tracking-widest text-slate-500">Analyst sign-in</p>
        <div className="mt-4 space-y-3">
          <input
            value={email} onChange={(e) => setEmail(e.target.value)} placeholder="Email"
            className="w-full rounded-lg border border-tlborder bg-tlpanel2 px-3 py-2 text-sm outline-none focus:border-tlcyan"
          />
          <input
            type="password" value={password} onChange={(e) => setPassword(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && submit()} placeholder="Password"
            className="w-full rounded-lg border border-tlborder bg-tlpanel2 px-3 py-2 text-sm outline-none focus:border-tlcyan"
          />
          {err && <p className="text-xs text-crit">{err}</p>}
          <button
            onClick={submit} disabled={busy}
            className="w-full rounded-lg bg-tlcyan px-3 py-2 text-sm font-medium text-tlnavy hover:bg-tlcyanb disabled:opacity-60"
          >
            {busy ? "Signing in…" : "Sign in"}
          </button>
          <p className="text-center text-[11px] text-slate-500">
            demo: admin@threatlens.local / threatlens
          </p>
        </div>
      </div>
    </div>
  );
}
