const API_BASE = "http://localhost:8000/api";

export function getAuthToken(): string | null {
  if (typeof window !== "undefined") {
    return localStorage.getItem("doctorai_token");
  }
  return null;
}

export function setAuthToken(token: string) {
  if (typeof window !== "undefined") {
    localStorage.setItem("doctorai_token", token);
  }
}

export function removeAuthToken() {
  if (typeof window !== "undefined") {
    localStorage.removeItem("doctorai_token");
  }
}

async function request(path: string, options: RequestInit = {}) {
  const token = getAuthToken();
  const headers = {
    "Content-Type": "application/json",
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...options.headers,
  };

  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  if (res.status === 204) {
    return null;
  }

  const data = await res.json();
  if (!res.ok) {
    throw new Error(data.detail || "Something went wrong");
  }
  return data;
}

export const api = {
  // Auth
  register: (payload: any) => request("/auth/register", { method: "POST", body: JSON.stringify(payload) }),
  login: (payload: any) => request("/auth/login", { method: "POST", body: JSON.stringify(payload) }),
  me: () => request("/auth/me", { method: "GET" }),

  // Medications
  getMedications: (activeOnly = false) => request(`/medications?active_only=${activeOnly}`),
  addMedication: (payload: any) => request("/medications", { method: "POST", body: JSON.stringify(payload) }),
  updateMedication: (id: number, payload: any) => request(`/medications/${id}`, { method: "PUT", body: JSON.stringify(payload) }),
  deleteMedication: (id: number) => request(`/medications/${id}`, { method: "DELETE" }),
  logMedicationDose: (id: number, status: string) => request(`/medications/${id}/log`, { method: "POST", body: JSON.stringify({ status }) }),

  // Appointments
  getAppointments: () => request("/appointments"),
  addAppointment: (payload: any) => request("/appointments", { method: "POST", body: JSON.stringify(payload) }),
  updateAppointment: (id: number, payload: any) => request(`/appointments/${id}`, { method: "PUT", body: JSON.stringify(payload) }),
  deleteAppointment: (id: number) => request(`/appointments/${id}`, { method: "DELETE" }),

  // Health Journal
  getJournalEntries: () => request("/journal"),
  addJournalEntry: (payload: any) => request("/journal", { method: "POST", body: JSON.stringify(payload) }),

  // Wellness Logs
  getWellnessLogs: () => request("/wellness"),
  addWellnessLog: (payload: any) => request("/wellness", { method: "POST", body: JSON.stringify(payload) }),

  // Multi-Agent Chat
  chat: (message: string) => request("/agent/chat", { method: "POST", body: JSON.stringify({ message }) }),

  // Analytics
  getAnalytics: () => request("/analytics"),
};
