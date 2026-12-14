# Reviewed excerpt from the deployed Agent Control Center.
# Code is unchanged. Angle-bracket values replace real host addresses,
# private paths and Home Assistant entity identifiers, and must be supplied
# per installation. An excerpt for review, not a deployable service.
from __future__ import annotations

import os
import sqlite3
import time

from backend.adapters.base import DisconnectedAdapter

# Default Hermes profile state DBs. Overridable via the constructor.
DEFAULT_PROFILES = {
    'atlas': '<AGENT_STATE_DIR>/atlas/state.db',
    'kim': '<AGENT_STATE_DIR>/kim/state.db',
    'quinn': '<AGENT_STATE_DIR>/quinn/state.db',
}

_SUM_COLUMNS = (
    'input_tokens',
    'output_tokens',
    'cache_read_tokens',
    'cache_write_tokens',
    'reasoning_tokens',
    'api_call_count',
    'estimated_cost_usd',
)


class HermesAdapter(DisconnectedAdapter):
    """Read-only reader of Hermes profile state DBs (session_model_usage)."""

    name = 'Hermes'

    def __init__(self, profiles: dict[str, str] | None = None, transport=None):
        self.profiles = dict(profiles) if profiles is not None else dict(DEFAULT_PROFILES)
        self.transport = transport  # unused; kept for signature symmetry

    @staticmethod
    def _read_profile(db_path: str) -> dict | None:
        """Sum session_model_usage for one profile DB, read-only.

        Returns None if the DB or table is missing/unreadable. Never writes.
        """
        if not db_path or not os.path.exists(db_path):
            return None
        conn = None
        try:
            conn = sqlite3.connect('file:%s?mode=ro' % db_path, uri=True, timeout=5)
            cur = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='session_model_usage'"
            )
            if cur.fetchone() is None:
                return None
            row = conn.execute(
                'SELECT '
                'COALESCE(SUM(input_tokens),0), '
                'COALESCE(SUM(output_tokens),0), '
                'COALESCE(SUM(cache_read_tokens),0), '
                'COALESCE(SUM(cache_write_tokens),0), '
                'COALESCE(SUM(reasoning_tokens),0), '
                'COALESCE(SUM(api_call_count),0), '
                'COALESCE(SUM(estimated_cost_usd),0.0), '
                'COUNT(DISTINCT session_id), '
                'MAX(last_seen) '
                'FROM session_model_usage'
            ).fetchone()
        except sqlite3.Error:
            return None
        finally:
            if conn is not None:
                conn.close()
        if row is None:
            return None
        return {
            'input_tokens': int(row[0]),
            'output_tokens': int(row[1]),
            'cache_read_tokens': int(row[2]),
            'cache_write_tokens': int(row[3]),
            'reasoning_tokens': int(row[4]),
            'api_call_count': int(row[5]),
            'estimated_cost_usd': float(row[6]),
            'sessions': int(row[7]),
            'last_seen': float(row[8]) if row[8] is not None else None,
        }

    def token_usage(self) -> dict:
        """Return {agent_id -> usage dict} summed per profile.

        Profiles whose DB/table is missing or unreadable are omitted.
        """
        usage: dict[str, dict] = {}
        for agent_id, db_path in self.profiles.items():
            summary = self._read_profile(db_path)
            if summary is not None:
                usage[agent_id] = summary
        return usage

    # Agents are not distinguishable at the process/cgroup level (all appear as
    # 'Hermes' Electron processes), so liveness is derived purely from the
    # read-only state DB: MAX(session_model_usage.last_seen) per profile.
    ACTIVE_WINDOW_SECONDS = 120.0

    def activity(self) -> dict:
        """Return {agent_id -> {last_seen: float|None, active: bool}}.

        last_seen is the newest session_model_usage.last_seen for the profile
        (read-only). active is True when last_seen is within ACTIVE_WINDOW_SECONDS
        of now. Profiles whose DB/table is missing or unreadable are omitted.
        """
        now = time.time()
        result: dict[str, dict] = {}
        for agent_id, db_path in self.profiles.items():
            summary = self._read_profile(db_path)
            if summary is None:
                continue
            last_seen = summary.get('last_seen')
            active = last_seen is not None and (now - last_seen) < self.ACTIVE_WINDOW_SECONDS
            result[agent_id] = {'last_seen': last_seen, 'active': bool(active)}
        return result
