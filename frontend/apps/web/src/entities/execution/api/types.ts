export type ExecutionStatus =
  | "pending"
  | "planning"
  | "running"
  | "waiting_for_input"
  | "waiting_for_approval"
  | "completed"
  | "failed";

export type AgentStatus = "pending" | "running" | "completed" | "failed";

export interface ExecutionRequest {
  task_id?: string | null;
  user_id?: string | null;
  project_id?: string | null;
  user_request: string;
  source_video_ids: string[];
}

export interface ExecutionStep {
  agent: string;
  action: string;
  status: AgentStatus;
  depends_on?: string[];
  input_refs: string[];
  output_refs: string[];
}

export interface ExecutionError {
  [key: string]: unknown;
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
  execution_plan: ExecutionStep[];
  errors: ExecutionError[];
  requires_approval: boolean;
}
