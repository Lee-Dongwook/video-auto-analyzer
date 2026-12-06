import { apiClient } from "@/shared/api/client";

import type {
  ExecutionRequest,
  ExecutionResponse,
  ExecutionStateResponse,
} from "./types";

export const executionApi = {
  create(request: ExecutionRequest): Promise<ExecutionResponse> {
    return apiClient("/executions", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(request),
    });
  },

  getState(threadId: string): Promise<ExecutionStateResponse> {
    return apiClient(`/executions/${threadId}`);
  },
};
