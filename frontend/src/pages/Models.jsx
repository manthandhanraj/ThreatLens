import { useEffect, useState } from "react";
import ModelPanel from "../components/ModelPanel";
import { getModelInfo } from "../api/threatlens";

export default function Models() {
  const [info, setInfo] = useState(null);
  useEffect(() => { getModelInfo().then(setInfo).catch(() => {}); }, []);
  return (
    <div className="space-y-4">
      <h1 className="text-lg font-semibold">Model Performance</h1>
      {info ? <ModelPanel info={info} /> : <p className="text-sm text-slate-500">Loading…</p>}
    </div>
  );
}
