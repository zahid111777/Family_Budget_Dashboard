import axios from "axios";

// Resolve the API base URL:
// Priority: localStorage "api_base_url" → NEXT_PUBLIC_API_URL env var → http://localhost:8000
export function getApiBaseUrl(): string {
  if (typeof window !== "undefined") {
    const saved = localStorage.getItem("api_base_url");
    if (saved) return saved;
  }
  return process.env.NEXT_PUBLIC_API_URL || "http://localhost:8005";
}

const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL || "http://localhost:8005",
  headers: { "Content-Type": "application/json" },
});

// Request interceptor: apply dynamic base URL + auth token
api.interceptors.request.use((config) => {
  if (typeof window !== "undefined") {
    // Dynamic base URL (user preference overrides compile-time env var)
    config.baseURL = getApiBaseUrl();

    const token = localStorage.getItem("access_token");
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
  }
  return config;
});

// Response interceptor for token refresh
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    if (error.response?.status === 401) {
      if (typeof window !== "undefined") {
        const refreshToken = localStorage.getItem("refresh_token");
        if (refreshToken && !error.config._retry) {
          error.config._retry = true;
          try {
            const res = await axios.post(
              `${getApiBaseUrl()}/auth/refresh`,
              null,
              { params: { refresh_token: refreshToken } }
            );
            localStorage.setItem("access_token", res.data.access_token);
            localStorage.setItem("refresh_token", res.data.refresh_token);
            error.config.headers.Authorization = `Bearer ${res.data.access_token}`;
            return api(error.config);
          } catch {
            localStorage.removeItem("access_token");
            localStorage.removeItem("refresh_token");
            window.location.href = "/login";
          }
        } else {
          localStorage.removeItem("access_token");
          localStorage.removeItem("refresh_token");
          window.location.href = "/login";
        }
      }
    }
    return Promise.reject(error);
  }
);

export default api;
