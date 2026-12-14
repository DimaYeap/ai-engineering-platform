# Reviewed excerpt from the deployed Agent Control Center.
# Code is unchanged. Angle-bracket values replace real host addresses,
# private paths and Home Assistant entity identifiers, and must be supplied
# per installation. An excerpt for review, not a deployable service.
from __future__ import annotations

from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator

AgentStatus = Literal['ONLINE', 'IDLE', 'WORKING', 'WAITING', 'ERROR', 'OFFLINE']
TaskStatus = Literal['QUEUED', 'ASSIGNED', 'RUNNING', 'WAITING', 'DONE', 'FAILED', 'CANCELLED']


class Strict(BaseModel):
    model_config = ConfigDict(extra='forbid', allow_inf_nan=False)


class Owner(Strict):
    id: str = Field(pattern=r'^[a-z0-9][a-z0-9_-]{0,63}$')
    name: str
    host: str
    cgroup: str | None = None
    pid_file: str | None = None


class Agent(Owner):
    role: str
    framework: str
    color: str = 'violet'


class Node(Strict):
    id: str
    name: str
    expected_ram_gb: int | None = None
    memory_kind: str = 'unknown'


class Registry(Strict):
    nodes: list[Node]
    agents: list[Agent]
    shared_services: list[Owner] = Field(default_factory=list)

    @model_validator(mode='after')
    def validate_ids(self):
        nodes = [n.id for n in self.nodes]
        owners = self.agents + self.shared_services
        ids = [a.id for a in owners]
        if len(set(nodes)) != len(nodes) or len(set(ids)) != len(ids):
            raise ValueError('Duplicate registry ID')
        if any(a.host not in nodes for a in owners):
            raise ValueError('Unknown host in registry')
        return self


class Resources(Strict):
    cpu_percent: float | None = Field(default=None, ge=0)
    cpu_host_percent: float | None = Field(default=None, ge=0)
    ram_bytes: int | None = Field(default=None, ge=0)
    ram_percent: float | None = Field(default=None, ge=0)
    gpu_percent: float | None = Field(default=None, ge=0, le=100)
    vram_bytes: int | None = Field(default=None, ge=0)
    disk_read_bps: float | None = Field(default=None, ge=0)
    disk_write_bps: float | None = Field(default=None, ge=0)
    net_recv_bps: float | None = Field(default=None, ge=0)
    net_sent_bps: float | None = Field(default=None, ge=0)
    reason: str | None = None


class ProcessInfo(Strict):
    pid: int = Field(gt=0)
    ppid: int = Field(ge=0)
    name: str
    create_time: float


class OwnerMetrics(Strict):
    resources: Resources = Field(default_factory=Resources)
    processes: list[ProcessInfo] = Field(default_factory=list, max_length=4096)
    uptime_seconds: float | None = None


class GPU(Strict):
    device: str
    busy_percent: float | None = Field(default=None, ge=0, le=100)
    vram_used: int | None = Field(default=None, ge=0)
    vram_total: int | None = Field(default=None, ge=0)
    gtt_used: int | None = Field(default=None, ge=0)


class ModelInfo(Strict):
    name: str
    loaded: bool
    size_bytes: int | None = None
    loaded_bytes: int | None = None
    vram_bytes: int | None = None
    process: int | None = None


class Snapshot(Strict):
    node_id: str
    hostname: str
    collected_at: float
    cpu_count: int = Field(gt=0)
    resources: Resources
    ram_total: int = Field(ge=0)
    disk_total: int = Field(ge=0)
    disk_used: int = Field(ge=0)
    load_average: list[float] = Field(min_length=3, max_length=3)
    uptime_seconds: float = Field(ge=0)
    gpus: list[GPU] = Field(default_factory=list, max_length=32)
    owners: dict[str, OwnerMetrics]
    models: list[ModelInfo] = Field(default_factory=list, max_length=1000)
    models_error: str | None = None
    models_collected_at: float | None = None
    warnings: list[str] = Field(default_factory=list, max_length=100)


class TaskCreate(Strict):
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(default='', max_length=10000)
    agent_id: str
    parent_id: str | None = None
    priority: Literal['LOW', 'NORMAL', 'HIGH', 'URGENT'] = 'NORMAL'

    @model_validator(mode='after')
    def title_nonblank(self):
        self.title = self.title.strip()
        if not self.title:
            raise ValueError('Title must not be blank')
        return self


class TaskUpdate(Strict):
    version: int = Field(ge=1)
    status: TaskStatus
    progress: int | None = Field(default=None, ge=0, le=100)
    result: str | None = Field(default=None, max_length=20000)
    error: str | None = Field(default=None, max_length=10000)


class ActivityCreate(Strict):
    agent_id: str
    target: str | None = None
    message: str = Field(min_length=1, max_length=2000)
    level: Literal['INFO', 'WARNING', 'ERROR'] = 'INFO'


class RuntimeEvent(Strict):
    agent_id: str
    status: AgentStatus
    model: str | None = None
    task_id: str | None = None


class TraceRef(Strict):
    session_id: str | None = Field(default=None, max_length=200)
    trace_id: str | None = Field(default=None, max_length=200)
    trace_url: str | None = Field(default=None, max_length=2000)
    replay_url: str | None = Field(default=None, max_length=2000)
    error_status: str | None = Field(default=None, max_length=2000)


class ModelRequest(Strict):
    agent_id: str
    node_id: str
    model: str = Field(min_length=1, max_length=200)
    tokens: int | None = Field(default=None, ge=0)
    duration_seconds: float | None = Field(default=None, gt=0)


class PlugReading(Strict):
    entity: str = Field(min_length=1, max_length=200)
    watts: float = Field(ge=0)
    friendly_name: str | None = Field(default=None, max_length=200)


class PlugReport(Strict):
    readings: list[PlugReading] = Field(default_factory=list, max_length=64)
