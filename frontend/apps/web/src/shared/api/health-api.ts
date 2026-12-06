import { apiClient } from "./client";

import type { HealthResponse, ReadinessResponse } from "./types";

export const healthApi = {
  checkLive(): Promise<HealthResponse> {
    return apiClient("/health/live");
  },

  checkReady(): Promise<ReadinessResponse> {
    return apiClient("/health/ready");
  },
};
