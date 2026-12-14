const CONTROLLER_URL = "http://127.0.0.1:4174";

export interface DeveloperService {
  id: string;
  label: string;
  status: "running" | "stopped";
  pid: number | null;
}

export interface DeveloperLog {
  id: string;
  timestamp: string;
  service: string;
  message: string;
  type: "info" | "error";
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${CONTROLLER_URL}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...init?.headers,
    },
  });

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.error ?? "Developer Controller request failed");
  }

  return data as T;
}

export const developerApi = {
  getStatus: () => request<{ services: DeveloperService[] }>("/api/status"),

  getLogs: () => request<{ logs: DeveloperLog[] }>("/api/logs"),

  start: (service: string) =>
    request<{ service: DeveloperService }>(`/api/services/${service}/start`, {
      method: "POST",
    }),

  stop: (service: string) =>
    request<{ service: DeveloperService }>(`/api/services/${service}/stop`, {
      method: "POST",
    }),

  restart: (service: string) =>
    request<{ service: DeveloperService }>(`/api/services/${service}/restart`, {
      method: "POST",
    }),
};
