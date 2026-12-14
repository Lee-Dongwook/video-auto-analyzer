import { apiClient } from "./client";

export interface LivenessResponse {
  status: "ok";
}

export interface ReadinessResponse {
  status: "ready" | "not_ready";
  checks: {
    ffmpeg: boolean;
    ffprobe: boolean;
  };
}

export const healthApi = {
  checkLiveness: () => apiClient<LivenessResponse>("/health/live"),

  checkReadiness: () => apiClient<ReadinessResponse>("/health/ready"),
};
