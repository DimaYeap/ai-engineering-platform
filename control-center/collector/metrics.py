# Reviewed excerpt from the deployed Agent Control Center.
# Code is unchanged. Angle-bracket values replace real host addresses,
# private paths and Home Assistant entity identifiers, and must be supplied
# per installation. An excerpt for review, not a deployable service.
"""Unprivileged process metrics; no command-line heuristics or invented attribution."""
from __future__ import annotations
import json
import os
import socket
import time
from pathlib import Path
import psutil
from backend.schemas import Registry, Resources, OwnerMetrics, ProcessInfo, Snapshot, GPU


def assign_owners(parents: dict[int, int], explicit: dict[int, set[str]]) -> tuple[dict[int, str], list[int]]:
    """Nearest explicit boundary wins; conflicts block inheritance down that branch."""
    result: dict[int, str] = {}
    conflicts = []
    for pid in parents:
        current, visited = pid, set()
        while current in parents and current not in visited:
            visited.add(current)
            if current in explicit:
                candidates = explicit[current]
                if len(candidates) == 1:
                    result[pid] = next(iter(candidates))
                else:
                    conflicts.append(pid)
                break
            current = parents[current]
    return result, conflicts


def read_number(path: Path) -> int | None:
    try:
        return max(0, int(path.read_text().strip()))
    except (OSError, ValueError):
        return None


def gpu_metrics(root=Path('/sys/class/drm')) -> list[GPU]:
    found, seen = [], set()
    for path in sorted(root.glob('card[0-9]*/device')):
        try:
            if path.resolve() in seen or (path / 'vendor').read_text().strip() != '0x1002':
                continue
            seen.add(path.resolve())
        except OSError:
            continue
        busy = read_number(path / 'gpu_busy_percent')
        found.append(GPU(device=path.parent.name, busy_percent=busy if busy is not None and busy <= 100 else None,
                         vram_used=read_number(path / 'mem_info_vram_used'), vram_total=read_number(path / 'mem_info_vram_total'),
                         gtt_used=read_number(path / 'mem_info_gtt_used')))
    return found


class Collector:
    def __init__(self, registry: Registry, node_id: str):
        if node_id not in {n.id for n in registry.nodes}:
            raise ValueError('Unknown collector node')
        self.node_id = node_id
        self.owners = [a for a in registry.agents + registry.shared_services if a.host == node_id]
        self.owner_ids = {a.id for a in self.owners}
        self.previous: dict[tuple[int, float], tuple[float, float, int | None, int | None]] = {}
        self.host_previous = None
        self.sampled_cpu = False
        psutil.cpu_percent(None)  # prime non-blocking system CPU counters

    def sample(self) -> Snapshot:
        now, mono = time.time(), time.monotonic()
        warnings = []
        try:
            if int(Path('/proc/self/stat').read_text().split()[0]) != os.getpid():
                warnings.append('Procfs PID namespace differs from collector; PIDs refer to visible procfs. Run natively on the target host.')
        except (OSError, ValueError):
            pass
        processes = {}
        explicit: dict[int, set[str]] = {}
        denied = 0
        pid_roots = {}
        for owner in self.owners:
            if owner.pid_file:
                try:
                    root = json.loads(Path(owner.pid_file).read_text())
                    pid_roots[owner.id] = (int(root['pid']), float(root['create_time']))
                except (OSError, ValueError, KeyError, TypeError):
                    warnings.append(f'{owner.id}: PID file unavailable or invalid')
        for proc in psutil.process_iter(['pid', 'ppid', 'name', 'create_time']):
            try:
                info = proc.info
                if info['create_time'] is None:
                    continue
                with proc.oneshot():
                    cpu = proc.cpu_times()
                    rss = proc.memory_info().rss
                try:
                    io = proc.io_counters()
                    read, write = io.read_bytes, io.write_bytes
                except (psutil.Error, AttributeError):
                    read = write = None
                tags = set()
                try:
                    # Never transmit environment values, command lines or secrets.
                    tag = proc.environ().get('ACC_AGENT_ID')
                    if tag in self.owner_ids:
                        tags.add(tag)
                    elif tag:
                        tags.add('__unregistered__')
                except psutil.Error:
                    denied += 1
                try:
                    cgroups = [line.split(':', 2)[2] for line in Path(f'/proc/{proc.pid}/cgroup').read_text().splitlines()]
                except (OSError, IndexError):
                    cgroups = []
                for owner in self.owners:
                    if owner.cgroup and any(p == owner.cgroup.rstrip('/') or p.startswith(owner.cgroup.rstrip('/') + '/') for p in cgroups):
                        tags.add(owner.id)
                    root = pid_roots.get(owner.id)
                    if root and root[0] == proc.pid and abs(root[1] - info['create_time']) < 0.001:
                        tags.add(owner.id)
                if tags:
                    explicit[proc.pid] = tags
                processes[proc.pid] = (info, cpu.user + cpu.system, rss, read, write)
            except (psutil.Error, OSError):
                continue
        mapping, conflicts = assign_owners({pid: p[0]['ppid'] for pid, p in processes.items()}, explicit)
        if conflicts:
            warnings.append(f'{len(conflicts)} processes excluded due to conflicting ownership')
        if denied:
            warnings.append(f'{denied} process environments inaccessible; attribution may be incomplete')
        memory = psutil.virtual_memory()
        cores = psutil.cpu_count() or 1
        owners = {}
        next_previous = {}
        for pid, (info, cpu, rss, read, write) in processes.items():
            next_previous[(pid, info['create_time'])] = (mono, cpu, read, write)
        for owner in self.owners:
            members = [p for pid, p in processes.items() if mapping.get(pid) == owner.id]
            cpu_values, reads, writes = [], [], []
            for info, cpu, rss, read, write in members:
                previous = self.previous.get((info['pid'], info['create_time']))
                if previous and mono > previous[0]:
                    dt = mono - previous[0]
                    cpu_values.append(max(0, (cpu - previous[1]) / dt * 100))
                    if read is not None and previous[2] is not None:
                        reads.append(max(0, (read - previous[2]) / dt))
                    if write is not None and previous[3] is not None:
                        writes.append(max(0, (write - previous[3]) / dt))
            complete = len(cpu_values) == len(members) and bool(members)
            ram = sum(p[2] for p in members) if members else None
            owners[owner.id] = OwnerMetrics(
                resources=Resources(cpu_percent=sum(cpu_values) if complete else None,
                                    cpu_host_percent=sum(cpu_values) / cores if complete else None,
                                    ram_bytes=ram, ram_percent=ram / memory.total * 100 if ram is not None else None,
                                    disk_read_bps=sum(reads) if members and len(reads) == len(members) else None,
                                    disk_write_bps=sum(writes) if members and len(writes) == len(members) else None,
                                    reason='RSS sum; GPU and network not attributable' if members else 'No explicitly assigned process found'),
                processes=[ProcessInfo(pid=p[0]['pid'], ppid=p[0]['ppid'], name=p[0]['name'] or 'unknown', create_time=p[0]['create_time']) for p in members],
                uptime_seconds=max(0, now - min(p[0]['create_time'] for p in members)) if members else None)
        self.previous = next_previous
        disk = psutil.disk_usage('/')
        dio = psutil.disk_io_counters()
        net = psutil.net_io_counters()
        rates = {}
        counters = {'disk_read_bps': dio.read_bytes if dio else None, 'disk_write_bps': dio.write_bytes if dio else None,
                    'net_recv_bps': net.bytes_recv if net else None, 'net_sent_bps': net.bytes_sent if net else None}
        if self.host_previous:
            stamp, old = self.host_previous
            rates = {k: max(0, (v - old[k]) / (mono - stamp)) if v is not None and old[k] is not None else None for k, v in counters.items()}
        self.host_previous = (mono, counters)
        cpu_percent = psutil.cpu_percent(None)
        if not self.sampled_cpu:
            cpu_percent = None
        self.sampled_cpu = True
        gpus = gpu_metrics()
        return Snapshot(node_id=self.node_id, hostname=socket.gethostname(), collected_at=now, cpu_count=cores,
                        resources=Resources(cpu_percent=cpu_percent, ram_bytes=memory.used, ram_percent=memory.percent, **rates),
                        ram_total=memory.total, disk_total=disk.total, disk_used=disk.used, load_average=list(psutil.getloadavg()),
                        uptime_seconds=max(0, now - psutil.boot_time()), gpus=gpus, owners=owners, warnings=warnings[:100])
