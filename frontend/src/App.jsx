import { useCallback, useEffect, useState } from "react";
import TopBar from "./components/TopBar";
import AlertDetail from "./components/AlertDetail";
import Dashboard from "./pages/Dashboard";
import Alerts from "./pages/Alerts";
import Models from "./pages/Models";
import Login from "./pages/Login";
import { getHealth } from "./api/threatlens";
import { getAuthConfig, getToken, getUser, logout } from "./api/auth";

export default function App() {
  const [tab, setTab] = useState("dashboard");
  const [selected, setSelected] = useState(null);
  const [refreshKey, setRefreshKey] = useState(0);
  const [connected, setConnected] = useState(false);
  const [authEnabled, setAuthEnabled] = useState(false);
  const [token, setToken] = useState(getToken());

  const refresh = useCallback(() => setRefreshKey((k) => k + 1), []);

  useEffect(() => {
    getAuthConfig().then((c) => setAuthEnabled(!!c.auth_enabled)).catch(() => {});
    const ping = () => getHealth().then(() => setConnected(true)).catch(() => setConnected(false));
    ping();
    const t = setInterval(ping, 10000);
    return () => clearInterval(t);
  }, []);

  const needLogin = authEnabled && !token;
  if (needLogin) return <Login onLogin={() => setToken(getToken())} />;

  const doLogout = () => { logout(); setToken(null); };

  return (
    <div className="min-h-screen">
      <TopBar active={tab} onChange={setTab} connected={connected}
              user={authEnabled ? getUser() : null} onLogout={doLogout} />
      <main className="mx-auto max-w-[1400px] p-4 md:p-6">
        {tab === "dashboard" && <Dashboard refreshKey={refreshKey} onSelect={setSelected} onRefresh={refresh} />}
        {tab === "alerts" && <Alerts refreshKey={refreshKey} onSelect={setSelected} />}
        {tab === "models" && <Models />}
      </main>
      <AlertDetail alertId={selected} onClose={() => setSelected(null)} onChanged={refresh} />
    </div>
  );
}
