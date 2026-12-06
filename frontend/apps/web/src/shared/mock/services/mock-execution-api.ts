import type {
  ExecutionRequest,
  ExecutionResponse,
  ExecutionStateResponse,
} from "@/entities/execution/api/types";

import { createMockExecutionState } from "../data/execution";
import { delay, createMockId } from "../utils";

interface MockExecutionRecord {
  threadId: string;
  taskId: string;
  request: ExecutionRequest;
  readCount: number;
}

const executions = new Map<string, MockExecutionRecord>();

export const mockExecutionApi = {
  async create(request: ExecutionRequest): Promise<ExecutionResponse> {
    await delay(500);

    const threadId = createMockId();
    const taskId = request.task_id ?? createMockId();

    executions.set(threadId, {
      threadId,
      taskId,
      request,
      readCount: 0,
    });

    return {
      thread_id: threadId,
      task_id: taskId,
      task_status: "planning",
      next_agent: "VideoAnalysisAgent",
    };
  },

  async getState(threadId: string): Promise<ExecutionStateResponse> {
    await delay(300);

    const execution = executions.get(threadId);

    if (!execution) {
      throw new Error("Execution not found");
    }

    execution.readCount += 1;

    if (execution.readCount <= 1) {
      return createMockExecutionState(
        threadId,
        execution.taskId,
        "planning",
        "ContentPlanningAgent",
      );
    }

    if (execution.readCount <= 2) {
      return createMockExecutionState(
        threadId,
        execution.taskId,
        "running",
        "TimelineAgent",
      );
    }

    return createMockExecutionState(
      threadId,
      execution.taskId,
      "completed",
      null,
    );
  },
};
