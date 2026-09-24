import client from "./client";

export const getHealth = () => client.get("/health").then((r) => r.data);
export const getStats = () => client.get("/dashboard/stats").then((r) => r.data);
export const getThreats = () => client.get("/dashboard/threats").then((r) => r.data);
export const getTimeline = (hours = 24) =>
  client.get(`/dashboard/timeline?hours=${hours}`).then((r) => r.data);
export const getAlerts = (params = {}) =>
  client.get("/alerts", { params }).then((r) => r.data);
export const getAlert = (id) => client.get(`/alerts/${id}`).then((r) => r.data);
export const updateAlert = (id, status) =>
  client.patch(`/alerts/${id}`, { status }).then((r) => r.data);
export const getModelInfo = () => client.get("/model/info").then((r) => r.data);
export const detectBatch = (events) =>
  client.post("/detect/batch", events).then((r) => r.data);
export const getExplain = (id) => client.get(`/alerts/${id}/explain`).then((r) => r.data);
