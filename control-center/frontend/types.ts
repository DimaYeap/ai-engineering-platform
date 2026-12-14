// Reviewed excerpt from the deployed Agent Control Center.
// Code is unchanged. Angle-bracket values replace real host addresses,
// private paths and Home Assistant entity identifiers, and must be supplied
// per installation. An excerpt for review, not a deployable service.
export type Resources = {
  cpu_percent: number | null;
  cpu_host_percent: number | null;
  ram_bytes: number | null;
  ram_percent: number | null;
  gpu_percent: number | null;
  vram_bytes: number | null;
  disk_read_bps: number | null;
  disk_write_bps: number | null;
  net_recv_bps: number | null;
  net_sent_bps: number | null;
  reason: string | null;
};
export type Trace = {
  session_id: string | null;
  trace_id: string | null;
  trace_url: string | null;
  replay_url: string | null;
  error_status: string | null;
};
export type Task = {
  id: string;
  title: string;
  description: string;
  agent_id: string;
  parent_id: string | null;
  status: string;
  priority: string;
  created_at: number;
  started_at: number | null;
  ended_at: number | null;
  duration_seconds: number | null;
  progress: number | null;
  result: string | null;
  error: string | null;
  version: number;
  trace: Trace | null;
};
export type Process = {
  pid: number;
  ppid: number;
  name: string;
  create_time: number;
};
export type Agent = {
  id: string;
  name: string;
  role: string;
  framework: string;
  host: string;
  color: string;
  status: string;
  stale: boolean;
  model: string | null;
  task: Task | null;
  runtime_task_id: string | null;
  last_seen: number | null;
  last_activity?: number | null;
  activity_source?: string | null;
  last_error?: string | null;
  resources: Resources;
  processes: Process[];
  uptime_seconds: number | null;
  memory_index?: {
    status: string;
    observed_at: number | null;
    last_success: number | null;
  } | null;
};
export type ControlAudit = {
  id?: string | number;
  at?: number | string;
  timestamp?: number | string;
  action?: string;
  actor?: string;
  target?: string;
  status?: string;
  outcome?: string;
  result?: string;
  detail?: string;
};
export type Node = {
  id: string;
  name: string;
  expected_ram_gb: number | null;
  memory_kind: string;
  status: string;
  hostname: string | null;
  last_seen: number | null;
  resources: Resources;
  ram_total?: number;
  cpu_count?: number;
  disk_total?: number;
  disk_used?: number;
  load_average?: number[];
  uptime_seconds?: number;
  gpus?: {
    device: string;
    busy_percent: number | null;
    vram_used: number | null;
    vram_total: number | null;
    gtt_used: number | null;
  }[];
  warnings?: string[];
  models_error?: string | null;
  history: { at: number; cpu: number | null; ram: number | null }[];
};
export type Model = {
  name: string;
  loaded: boolean;
  host: string;
  size_bytes: number | null;
  loaded_bytes: number | null;
  vram_bytes: number | null;
  process: number | null;
  users: string[];
  request_count: number | null;
  request_shares: Record<string, number>;
  tokens_per_second: number | null;
};
export type Activity = {
  id: number;
  at: number;
  agent_id: string;
  target: string | null;
  message: string;
  level: string;
};
export type Plug = {
  entity: string;
  friendly_name: string | null;
  watts: number;
};
export type TokenUsage = {
  input_tokens: number;
  output_tokens: number;
  cache_read_tokens: number;
  cache_write_tokens: number;
  reasoning_tokens: number;
  api_call_count: number;
  estimated_cost_usd: number;
  sessions: number;
};
export type State = {
  mode: "demo" | "live";
  at: number;
  agents: Agent[];
  nodes: Node[];
  tasks: Task[];
  activity: Activity[];
  models: Model[];
  shared_services: {
    id: string;
    name: string;
    host: string;
    resources: Resources;
    processes: Process[];
  }[];
  plugs: Plug[];
  plugs_stale: boolean;
  token_usage: Record<string, TokenUsage>;
  integrations: Record<string, string>;
};
