import { apiClient } from "@/shared/api/client";
import { env } from "@/shared/config/env";
import { mockExecutionApi } from "@/shared/mock/services/mock-execution-api";

import type {
  ExecutionRequest,
  ExecutionResponse,
  ExecutionStateResponse,
} from "./types";

export const executionApi = {
  create(request: ExecutionRequest): Promise<ExecutionResponse> {
    if (env.useMock) return mockExecutionApi.create(request);

    return apiClient("/executions", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(request),
    });
  },

  getState(threadId: string): Promise<ExecutionStateResponse> {
    if (env.useMock) return mockExecutionApi.getState(threadId);

    return apiClient(`/executions/${threadId}`);
  },
};
