import { useMutation } from "@tanstack/react-query";

import { executionApi } from "../api/execution-api";
import type { ExecutionRequest } from "../api/types";

export function useCreateExecution() {
  return useMutation({
    mutationFn: (request: ExecutionRequest) => executionApi.create(request),
  });
}
