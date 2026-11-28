const BASE = "/api/v1";

export const getToken = () => localStorage.getItem("token");
export const setToken = (token) => localStorage.setItem("token", token);
export const clearToken = () => localStorage.removeItem("token");

// One place for fetch: adds the JWT, turns errors into readable messages.
async function request(path, method = "GET", body) {
  const headers = { "Content-Type": "application/json" };
  const token = getToken();
  if (token) headers.Authorization = `Bearer ${token}`;

  let res;
  try {
    res = await fetch(BASE + path, { method, headers, body: body && JSON.stringify(body) });
  } catch {
    throw new Error("Cannot reach the server. Try again later.");
  }
  if (res.status === 204) return null;

  const data = await res.json().catch(() => null);
  if (!res.ok) {
    // expired/invalid token: forget it and go to the login page
    if (res.status === 401 && token && path !== "/auth/login") {
      clearToken();
      window.location.href = "/login";
    }
    const detail = data?.detail;
    throw new Error(Array.isArray(detail) ? detail.map((d) => d.msg).join(", ") : detail || "Request failed");
  }
  return data;
}

export const api = {
  signup: (username, password) => request("/auth/signup", "POST", { username, password }),
  login: (username, password) => request("/auth/login", "POST", { username, password }),
  me: () => request("/users/me"),
  updateUsername: (username) => request("/users/me", "PATCH", { username }),
  changePassword: (current_password, new_password) =>
    request("/users/me/password", "PUT", { current_password, new_password }),
  myTasks: () => request("/tasks/mine"),
  tags: () => request("/tags"),
  createTask: (body) => request("/tasks", "POST", body),
  updateTask: (id, body) => request(`/tasks/${id}`, "PATCH", body),
  deleteTask: (id) => request(`/tasks/${id}`, "DELETE"),
};
