import client from "./client";

export const getAuthConfig = () => client.get("/auth/config").then((r) => r.data);

export async function login(email, password) {
  const { data } = await client.post("/auth/login", { email, password });
  localStorage.setItem("tl_token", data.access_token);
  localStorage.setItem("tl_user", JSON.stringify({ name: data.name, role: data.role }));
  return data;
}

export function logout() {
  localStorage.removeItem("tl_token");
  localStorage.removeItem("tl_user");
}

export const getToken = () => localStorage.getItem("tl_token");
export function getUser() {
  try { return JSON.parse(localStorage.getItem("tl_user")); } catch { return null; }
}
