import type { ExecutionStateResponse } from "@/entities/execution/api/types";

export const mockExecutionPlan: Record<string, unknown>[] = [
  {
    step: 1,
    agent: "VideoAnalysisAgent",
    description: "Analyze source video and identify key moments.",
    status: "completed",
  },
  {
    step: 2,
    agent: "ContentPlanningAgent",
    description: "Select highlights and build a 30-second story.",
    status: "completed",
  },
  {
    step: 3,
    agent: "TimelineAgent",
    description: "Generate video and audio timeline clips.",
    status: "completed",
  },
  {
    step: 4,
    agent: "QualityCheckAgent",
    description: "Validate timeline and output settings.",
    status: "completed",
  },
];

export function createMockExecutionState(
  threadId: string,
  taskId: string,
  status: ExecutionStateResponse["task_status"],
  currentAgent: string | null,
): ExecutionStateResponse {
  return {
    thread_id: threadId,
    task_id: taskId,
    task_status: status,
    current_agent: currentAgent,
    next_agent: null,
    execution_plan: mockExecutionPlan,
    errors: [],
    requires_approval: false,
  };
}
