export type ExecutionStatus =
  | "pending"
  | "planning"
  | "running"
  | "waiting_for_input"
  | "waiting_for_approval"
  | "completed"
  | "failed";

export interface ExecutionRequest {
  task_id?: string | null;
  user_id?: string | null;
  project_id?: string | null;
  user_request: string;
  source_video_ids: string[];
}

export interface ExecutionResponse {
  thread_id: string;
  task_id: string;
  task_status: ExecutionStatus;
  next_agent: string | null;
}

export interface ExecutionStateResponse {
  thread_id: string;
  task_id: string | null;
  task_status: ExecutionStatus | null;
  current_agent: string | null;
  next_agent: string | null;
  execution_plan: Record<string, unknown>[];
  errors: Record<string, unknown>[];
  requires_approval: boolean;
}
