export interface ApiError {
  detail: string;
}

export interface HealthResponse {
  status: string;
}

export interface ReadinessResponse {
  status: "ready" | "not_ready";
  checks: {
    ffmpeg: boolean;
    ffprobe: boolean;
  };
}
