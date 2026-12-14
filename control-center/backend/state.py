# Reviewed excerpt from the deployed Agent Control Center.
# Code is unchanged. Angle-bracket values replace real host addresses,
# private paths and Home Assistant entity identifiers, and must be supplied
# per installation. An excerpt for review, not a deployable service.
import asyncio
import time
from collections import defaultdict, deque
from sqlalchemy import select
from backend.db import Task, Activity, serialize
from backend.schemas import Resources


class State:
    def __init__(self, registry, factory, mode):
        self.registry, self.factory, self.mode = registry, factory, mode
        self.snapshots = {}
        self.runtime = {}
        self.history = defaultdict(lambda: deque(maxlen=120))
        self.requests = deque(maxlen=10000)
        self.listeners = set()
        self.plugs = []            # list[dict{entity, friendly_name, watts}]
        self.plugs_at = None       # float | None: wall-clock of last plug report
        self.token_usage = {}      # agent_id -> usage dict
        self.token_usage_at = None # float | None: wall-clock of last token read
        self.hermes_activity = {}  # agent_id -> {last_seen: float|None, active: bool}
        self.hermes_activity_at = None  # float | None: wall-clock of last activity read
        self.openclaw_health = {}  # {reachable: bool, last_activity: float|None}
        self.openclaw_health_at = None  # float | None: wall-clock of last health read
        self.ava_memory_index = {'status': 'UNKNOWN', 'observed_at': None, 'last_success': None}
        self.ava_memory_index_at = None

    def set_ava_memory_index(self, reading):
        self.ava_memory_index = reading
        self.ava_memory_index_at = time.time()
        self.publish()

    def set_plugs(self, readings):
        """Store plug readings (list of dicts) with a receive timestamp."""
        self.plugs = readings
        self.plugs_at = time.time()
        self.publish()

    def set_token_usage(self, usage):
        """Store Hermes token usage (agent_id -> dict) with a receive timestamp."""
        self.token_usage = usage or {}
        self.token_usage_at = time.time()

    def set_hermes_activity(self, activity):
        """Store Hermes per-agent activity (agent_id -> {last_seen, active})."""
        self.hermes_activity = activity or {}
        self.hermes_activity_at = time.time()

    def set_openclaw_health(self, health):
        """Store OpenClaw gateway health ({reachable, last_activity})."""
        self.openclaw_health = health or {}
        self.openclaw_health_at = time.time()

    def ingest(self, snapshot):
        received = time.time()
        self.snapshots[snapshot.node_id] = (snapshot, received)
        self.history[snapshot.node_id].append({'at': received, 'cpu': snapshot.resources.cpu_percent, 'ram': snapshot.resources.ram_percent})
        self.publish()

    def publish(self):
        for queue in self.listeners:
            if queue.full():
                queue.get_nowait()
            queue.put_nowait(True)

    def export(self):
        now = time.time()
        while self.requests and now - self.requests[0][0] > 300:
            self.requests.popleft()
        with self.factory() as db:
            tasks = [serialize(t) for t in db.scalars(select(Task).order_by(Task.created_at.desc()).limit(500))]
            activity = [serialize(a) for a in db.scalars(select(Activity).order_by(Activity.id.desc()).limit(150))]
        nodes, agents, shared, models = [], [], [], []
        fresh_nodes = set()
        for node in self.registry.nodes:
            entry = self.snapshots.get(node.id)
            fresh = bool(entry and now - entry[1] <= 10)
            if fresh:
                fresh_nodes.add(node.id)
            snapshot = entry[0] if entry else None
            data = snapshot.model_dump() if fresh else {}
            nodes.append({**node.model_dump(), **{k: v for k, v in data.items() if k not in ('owners', 'models')},
                          'status': 'ONLINE' if fresh else ('STALE' if entry else 'OFFLINE'),
                          'last_seen': entry[1] if entry else None,
                          'hostname': snapshot.hostname if snapshot else None,
                          'resources': data.get('resources', Resources(reason='Collector offline or stale').model_dump()),
                          'history': list(self.history[node.id])})
            if fresh:
                for model in snapshot.models:
                    events = [e for _, e in self.requests if e.node_id == node.id and e.model == model.name]
                    counts = {a.id: sum(e.agent_id == a.id for e in events) for a in self.registry.agents}
                    instrumented = [e for e in events if e.tokens is not None and e.duration_seconds]
                    models.append({**model.model_dump(), 'host': node.id, 'users': [a for a, n in counts.items() if n],
                                   'request_count': len(events) if events else None, 'request_shares': {a: n / len(events) * 100 for a, n in counts.items() if n},
                                   'tokens_per_second': sum(e.tokens for e in instrumented) / sum(e.duration_seconds for e in instrumented) if instrumented else None})
            for service in [s for s in self.registry.shared_services if s.host == node.id]:
                metric = snapshot.owners.get(service.id) if fresh else None
                shared.append({**service.model_dump(), **(metric.model_dump() if metric else {'resources': Resources().model_dump(), 'processes': []})})
        for agent in self.registry.agents:
            entry = self.snapshots.get(agent.host)
            fresh = agent.host in fresh_nodes
            metric = entry[0].owners.get(agent.id) if fresh else None
            runtime = self.runtime.get(agent.id)
            live_event = runtime[0] if runtime and now - runtime[1] < 30 and fresh else None
            current = next((t for t in tasks if t['agent_id'] == agent.id and t['status'] in ('RUNNING', 'WAITING')), None)
            status = live_event.status if live_event else ('ONLINE' if metric and metric.processes else 'OFFLINE')
            last_activity = None
            activity_source = None
            # Live-mode activity overrides (only when no fresher runtime event exists).
            if self.mode != 'demo':
                if agent.framework == 'hermes':
                    info = self.hermes_activity.get(agent.id)
                    last_seen = info.get('last_seen') if info else None
                    last_activity = last_seen
                    activity_source = 'hermes-state-db'
                    if not live_event:
                        if info is None:
                            # No adapter entry means the profile DB is missing or
                            # unreadable: this is a real offline/error condition.
                            status = 'OFFLINE'
                        elif last_seen is None:
                            # The adapter returned an entry, so the profile DB is
                            # readable even though no model session exists yet.
                            status = 'IDLE'
                        else:
                            age = now - last_seen
                            # A readable Hermes profile without recent activity is
                            # idle, not offline. OFFLINE is reserved for a missing
                            # or unreadable profile/adapter entry.
                            status = 'WORKING' if age < 120 else 'IDLE'
                elif agent.framework == 'openclaw':
                    health = self.openclaw_health
                    reachable = bool(health.get('reachable'))
                    last_activity = health.get('last_activity')
                    activity_source = 'openclaw-gateway'
                    if not live_event:
                        if not reachable:
                            status = 'OFFLINE'
                        elif last_activity is not None and (now - last_activity) < 300:
                            status = 'WORKING'
                        else:
                            status = 'ONLINE'
            if self.mode == 'demo' and fresh:
                status = 'WORKING' if current else 'IDLE'
            memory_index = None
            if agent.id == 'ava':
                reading = self.ava_memory_index
                index_fresh = (self.mode == 'live' and self.ava_memory_index_at is not None
                               and now - self.ava_memory_index_at <= 120
                               and reading.get('observed_at') is not None
                               and 0 <= now - reading['observed_at'] <= 120)
                memory_index = {**reading, 'status': reading['status'] if index_fresh else 'UNKNOWN'}
            agents.append({**agent.model_dump(), 'status': status, 'stale': bool(entry and not fresh),
                **({'memory_index': memory_index} if memory_index is not None else {}),
                'model': live_event.model if live_event else None, 'task': current,
                'runtime_task_id': live_event.task_id if live_event else None,
                'last_seen': runtime[1] if live_event else (entry[1] if fresh and metric and metric.processes else None),
                'last_activity': last_activity, 'activity_source': activity_source,
                **(metric.model_dump() if metric else {'resources': Resources(reason='No current process metrics').model_dump(), 'processes': [], 'uptime_seconds': None})})
        plugs_stale = not (self.plugs_at is not None and now - self.plugs_at <= 30)
        plugs = [] if plugs_stale else list(self.plugs)
        token_usage = {} if self.mode == 'demo' else dict(self.token_usage)
        if self.mode == 'demo':
            hermes_status = 'MOCK'
            openclaw_status = 'MOCK'
        else:
            hermes_status = 'CONNECTED' if token_usage else 'NOT_CONNECTED'
            openclaw_status = 'CONNECTED' if self.openclaw_health.get('reachable') else 'NOT_CONNECTED'
        return {'mode': self.mode, 'at': now, 'agents': agents, 'nodes': nodes, 'tasks': tasks, 'activity': activity, 'models': models,
                'shared_services': shared, 'plugs': plugs, 'plugs_stale': plugs_stale, 'token_usage': token_usage,
                'integrations': {'openclaw': openclaw_status,
                'hermes': hermes_status, 'mt4': 'NOT_CONNECTED', 'agentops': 'REFERENCE_ONLY'}}
