export interface HealthResponse {
  status: "ok";
}

export interface ReadinessResponse {
  status: "ready" | "not_ready";
  checks: {
    ffmpeg: boolean;
    ffprobe: boolean;
  };
}

export interface ApiError {
  detail: string;
}
