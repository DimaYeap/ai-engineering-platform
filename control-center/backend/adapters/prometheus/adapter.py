# Reviewed excerpt from the deployed Agent Control Center.
# Code is unchanged. Angle-bracket values replace real host addresses,
# private paths and Home Assistant entity identifiers, and must be supplied
# per installation. An excerpt for review, not a deployable service.
from __future__ import annotations

import httpx
import math
import time

# node_exporter instance labels per node (host:9100). gpu-pc is offline.
NODE_INSTANCES = {
    't430': '<MONITORING_HOST>:9100',
    'pi': '<IOT_NODE_HOST>:9100',
    'm5': '<AI_HUB_HOST>:9100',
}

# Home Assistant power sensor entities exposed via hass_sensor_power_w.
PLUG_ENTITIES = [
    'sensor.<POWER_METER_1>_power',
    'sensor.<POWER_METER_2>_power',
    'sensor.<POWER_METER_3>_power',
    'sensor.<POWER_METER_4>_power',
]

DEFAULT_BASE_URL = 'http://<MONITORING_HOST>:9090'


class PrometheusAdapter:
    """Read-only Prometheus HTTP API client (GET /api/v1/query only)."""

    name = 'Prometheus'

    def __init__(self, base_url: str = DEFAULT_BASE_URL, transport=None):
        self.base_url = base_url.rstrip('/')
        self.transport = transport

    async def _query(self, client: httpx.AsyncClient, promql: str) -> list[dict]:
        """Run one instant query, returning the result vector or [] on any failure."""
        try:
            response = await client.get('/api/v1/query', params={'query': promql})
            response.raise_for_status()
            payload = response.json()
        except (httpx.HTTPError, ValueError):
            return []
        if not isinstance(payload, dict) or payload.get('status') != 'success':
            return []
        data = payload.get('data') or {}
        result = data.get('result')
        return result if isinstance(result, list) else []

    @staticmethod
    def _scalar(result: list[dict]) -> float | None:
        """Extract a single scalar value from a vector result, or None."""
        if not result:
            return None
        try:
            return float(result[0]['value'][1])
        except (KeyError, IndexError, TypeError, ValueError):
            return None

    async def ava_memory_index(self) -> dict:
        """Read Ava's index state; unknown unless both gauges are recent and valid."""
        selector = '{agent="ava"}'
        names = ('paused', 'status_timestamp_seconds', 'last_success_timestamp_seconds')
        values = {}
        try:
            async with httpx.AsyncClient(base_url=self.base_url, timeout=5,
                                         transport=self.transport, trust_env=False) as client:
                for name in names:
                    vector = await self._query(client, 'openclaw_memory_index_' + name + selector)
                    values[name] = (self._scalar(vector) if len(vector) == 1
                                    and vector[0].get('metric', {}).get('agent') == 'ava' else None)
        except (httpx.HTTPError, ValueError):
            values = {}
        stamp = values.get('status_timestamp_seconds')
        paused = values.get('paused')
        last = values.get('last_success_timestamp_seconds')
        now = time.time()
        fresh = stamp is not None and math.isfinite(stamp) and 0 <= now - stamp <= 120
        status = 'PAUSED' if fresh and paused == 1 else 'OK' if fresh and paused == 0 else 'UNKNOWN'
        return {'status': status,
                'observed_at': stamp if fresh else None,
                'last_success': last if last is not None and math.isfinite(last) and 0 < last <= now else None}

    @staticmethod
    def _node_queries(instance_ip: str) -> dict[str, str]:
        base = '{instance="%s"}' % instance_ip
        idle = '{instance="%s",mode="idle"}' % instance_ip
        root = '{instance="%s",mountpoint="/"}' % instance_ip
        return {
            'cpu_percent': 'clamp_min(100*(1-avg by(instance)(rate(node_cpu_seconds_total%s[2m]))),0)' % idle,
            'ram_percent': '100*(1-node_memory_MemAvailable_bytes%s/node_memory_MemTotal_bytes%s)' % (base, base),
            'ram_total': 'node_memory_MemTotal_bytes%s' % base,
            'ram_available': 'node_memory_MemAvailable_bytes%s' % base,
            'disk_total': 'node_filesystem_size_bytes%s' % root,
            'disk_avail': 'node_filesystem_avail_bytes%s' % root,
            'load1': 'node_load1%s' % base,
            'load5': 'node_load5%s' % base,
            'load15': 'node_load15%s' % base,
            'uptime_seconds': 'time()-node_boot_time_seconds%s' % base,
            'cpu_count': 'count by(instance)(node_cpu_seconds_total%s)' % idle,
        }

    async def node_metrics(self, instance_ip: str) -> dict:
        """Return node_exporter-derived metrics for one instance label.

        On any transport/timeout/empty-result condition the affected keys are
        None rather than raising.
        """
        queries = self._node_queries(instance_ip)
        raw: dict[str, float | None] = {key: None for key in queries}
        try:
            async with httpx.AsyncClient(base_url=self.base_url, timeout=5,
                                         transport=self.transport, trust_env=False) as client:
                for key, promql in queries.items():
                    raw[key] = self._scalar(await self._query(client, promql))
        except (httpx.HTTPError, ValueError):
            pass

        ram_total = raw['ram_total']
        ram_available = raw['ram_available']
        ram_bytes = None
        if ram_total is not None and ram_available is not None:
            ram_bytes = max(0, int(ram_total) - int(ram_available))

        disk_total = raw['disk_total']
        disk_avail = raw['disk_avail']
        disk_used = None
        if disk_total is not None and disk_avail is not None:
            disk_used = max(0, int(disk_total) - int(disk_avail))

        cpu_count = raw['cpu_count']

        return {
            'cpu_percent': raw['cpu_percent'],
            'ram_percent': raw['ram_percent'],
            'ram_bytes': ram_bytes,
            'disk_total': int(disk_total) if disk_total is not None else None,
            'disk_used': disk_used,
            'load1': raw['load1'],
            'load5': raw['load5'],
            'load15': raw['load15'],
            'uptime_seconds': raw['uptime_seconds'],
            'cpu_count': int(cpu_count) if cpu_count is not None else None,
        }

    async def plug_power(self) -> dict:
        """Return {entity -> watts} for every hass_sensor_power_w entity found.

        Missing/offline entities are simply absent from the result; failure
        yields an empty dict rather than raising.
        """
        try:
            async with httpx.AsyncClient(base_url=self.base_url, timeout=5,
                                         transport=self.transport, trust_env=False) as client:
                vector = await self._query(client, 'hass_sensor_power_w')
        except (httpx.HTTPError, ValueError):
            return {}
        result: dict[str, float] = {}
        for series in vector:
            try:
                entity = series['metric'].get('entity')
                value = float(series['value'][1])
            except (KeyError, IndexError, TypeError, ValueError):
                continue
            if entity:
                result[entity] = value
        return result
