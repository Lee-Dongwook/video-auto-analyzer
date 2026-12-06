import { useQuery } from "@tanstack/react-query";

import { executionApi } from "../api/execution-api";
import type { ExecutionStatus } from "../api/types";

export const executionKeys = {
  all: ["executions"] as const,
  detail: (threadId: string) => [...executionKeys.all, threadId] as const,
};

const TERMINAL_STATUSES: ExecutionStatus[] = ["completed", "failed"];

export function useExecutionState(threadId: string | null) {
  return useQuery({
    queryKey: executionKeys.detail(threadId ?? ""),
    queryFn: () => executionApi.getState(threadId!),
    enabled: Boolean(threadId),
    refetchInterval: (query) => {
      const status = query.state.data?.task_status;

      if (status && TERMINAL_STATUSES.includes(status)) {
        return false;
      }

      return 2000;
    },
  });
}
