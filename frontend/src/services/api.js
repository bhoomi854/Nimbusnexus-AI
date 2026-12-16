import axios from "axios";
const configured = import.meta.env.VITE_API_BASE_URL;
const local = /^http:\/\/(127\.0\.0\.1|localhost):8000\/?$/.test(
  configured || "",
);
const api = axios.create({
  baseURL: local ? "" : configured || "",
  withCredentials: true,
  timeout: 65000,
});
api.interceptors.response.use(
  (r) => r,
  (e) => {
    if (e.response?.status === 401 && !e.config.url.startsWith("/api/auth/"))
      window.dispatchEvent(new Event("nimbus:expired"));
    return Promise.reject(e);
  },
);
export async function submitAuth(endpoint, body = {}) {
  const { data } = await api.get("/api/auth/csrf");
  return (
    await api.post("/api/auth/" + endpoint, body, {
      headers: { "X-CSRF-Token": data.token },
    })
  ).data;
}
export default api;
