export default function ModelPanel({ info }) {
  if (!info) return null;
  const models = info.model_metrics || {};
  const rows = Object.entries(models);
  return (
    <div className="space-y-4">
      <div className="rounded-xl border border-tlborder bg-tlpanel p-4">
        <p className="text-xs uppercase tracking-wide text-slate-400">Detection Engine</p>
        <div className="mt-2 flex flex-wrap items-center gap-x-8 gap-y-2 text-sm">
          <span>Best model: <b className="text-tlcyan">{info.best_model}</b></span>
          <span className="text-slate-400">selected by {info.selected_by}</span>
          <span className="text-slate-400">features: {info.n_features}</span>
          <span className="text-slate-400">classes: {(info.classes || []).join(", ")}</span>
        </div>
      </div>

      <div className="overflow-hidden rounded-xl border border-tlborder bg-tlpanel">
        <table className="w-full text-sm">
          <thead className="bg-tlpanel2 text-left text-xs uppercase tracking-wide text-slate-400">
            <tr>
              <th className="px-4 py-2.5">Model</th>
              <th className="px-4 py-2.5">Accuracy</th>
              <th className="px-4 py-2.5">Macro-F1</th>
              <th className="px-4 py-2.5">Weighted-F1</th>
              <th className="px-4 py-2.5">ROC-AUC</th>
            </tr>
          </thead>
          <tbody>
            {rows.map(([name, m]) => (
              <tr key={name} className={`border-t border-tlborder/60 ${name === info.best_model ? "bg-tlcyan/5" : ""}`}>
                <td className="px-4 py-2.5 font-medium">
                  {name} {name === info.best_model && <span className="text-tlcyan">★</span>}
                </td>
                <td className="px-4 py-2.5 tabular-nums">{m.accuracy}</td>
                <td className="px-4 py-2.5 tabular-nums">{m.macro_f1}</td>
                <td className="px-4 py-2.5 tabular-nums">{m.weighted_f1}</td>
                <td className="px-4 py-2.5 tabular-nums">{m.roc_auc_macro_ovr ? m.roc_auc_macro_ovr.toFixed(3) : "—"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {info.anomaly_detector && (
        <div className="rounded-xl border border-tlborder bg-tlpanel p-4 text-sm">
          <p className="text-xs uppercase tracking-wide text-slate-400">Anomaly Detector (Isolation Forest)</p>
          <div className="mt-2 flex flex-wrap gap-x-8 gap-y-1 text-slate-300">
            <span>ROC-AUC (normal vs attack): <b>{info.anomaly_detector.roc_auc_normal_vs_attack}</b></span>
            <span className="text-slate-400">trained on {info.anomaly_detector.trained_on}</span>
          </div>
        </div>
      )}
    </div>
  );
}
