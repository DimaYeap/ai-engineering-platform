# Reviewed excerpt from the deployed Agent Control Center.
# Code is unchanged. Angle-bracket values replace real host addresses,
# private paths and Home Assistant entity identifiers, and must be supplied
# per installation. An excerpt for review, not a deployable service.
import sqlite3
import time

from backend.adapters.hermes.adapter import HermesAdapter

_SCHEMA = """
CREATE TABLE session_model_usage (
    session_id TEXT,
    model TEXT,
    billing_provider TEXT,
    billing_base_url TEXT,
    billing_mode TEXT,
    task TEXT,
    api_call_count INTEGER,
    input_tokens INTEGER,
    output_tokens INTEGER,
    cache_read_tokens INTEGER,
    cache_write_tokens INTEGER,
    reasoning_tokens INTEGER,
    estimated_cost_usd REAL,
    actual_cost_usd REAL,
    cost_status TEXT,
    cost_source TEXT,
    first_seen REAL,
    last_seen REAL
)
"""

# (session_id, model, api_calls, in, out, cache_r, cache_w, reasoning, est_cost)
_ROWS = [
    ('s1', 'opus', 3, 1000, 200, 50, 10, 5, 0.12),
    ('s1', 'sonnet', 2, 500, 100, 20, 0, 0, 0.03),
    ('s2', 'opus', 4, 2000, 400, 100, 30, 15, 0.25),
]


def _make_db(path, last_seen=None):
    conn = sqlite3.connect(path)
    conn.execute(_SCHEMA)
    for sid, model, calls, i, o, cr, cw, rt, cost in _ROWS:
        conn.execute(
            'INSERT INTO session_model_usage '
            '(session_id, model, api_call_count, input_tokens, output_tokens, '
            'cache_read_tokens, cache_write_tokens, reasoning_tokens, estimated_cost_usd, last_seen) '
            'VALUES (?,?,?,?,?,?,?,?,?,?)',
            (sid, model, calls, i, o, cr, cw, rt, cost, last_seen),
        )
    conn.commit()
    conn.close()


def test_token_usage_sums_per_profile(tmp_path):
    db = tmp_path / 'atlas_state.db'
    _make_db(str(db))

    adapter = HermesAdapter({'atlas': str(db)})
    usage = adapter.token_usage()

    assert set(usage) == {'atlas'}
    a = usage['atlas']
    assert a['input_tokens'] == 1000 + 500 + 2000
    assert a['output_tokens'] == 200 + 100 + 400
    assert a['cache_read_tokens'] == 50 + 20 + 100
    assert a['cache_write_tokens'] == 10 + 0 + 30
    assert a['reasoning_tokens'] == 5 + 0 + 15
    assert a['api_call_count'] == 3 + 2 + 4
    assert abs(a['estimated_cost_usd'] - (0.12 + 0.03 + 0.25)) < 1e-9
    assert a['sessions'] == 2  # distinct session_id: s1, s2


def test_token_usage_multiple_profiles(tmp_path):
    a_db = tmp_path / 'atlas.db'
    k_db = tmp_path / 'kim.db'
    _make_db(str(a_db))
    _make_db(str(k_db))

    usage = HermesAdapter({'atlas': str(a_db), 'kim': str(k_db)}).token_usage()
    assert set(usage) == {'atlas', 'kim'}
    assert usage['atlas']['input_tokens'] == usage['kim']['input_tokens'] == 3500


def test_missing_db_is_omitted(tmp_path):
    db = tmp_path / 'atlas.db'
    _make_db(str(db))
    usage = HermesAdapter({
        'atlas': str(db),
        'kim': str(tmp_path / 'does_not_exist.db'),
    }).token_usage()
    assert set(usage) == {'atlas'}


def test_missing_table_is_omitted(tmp_path):
    db = tmp_path / 'empty.db'
    conn = sqlite3.connect(str(db))
    conn.execute('CREATE TABLE other (x INTEGER)')
    conn.commit()
    conn.close()
    usage = HermesAdapter({'atlas': str(db)}).token_usage()
    assert usage == {}


def test_read_only_connection_does_not_write(tmp_path):
    db = tmp_path / 'atlas.db'
    _make_db(str(db))
    adapter = HermesAdapter({'atlas': str(db)})
    adapter.token_usage()

    # Re-open read-only and confirm row count is unchanged (3 rows, no inserts).
    conn = sqlite3.connect('file:%s?mode=ro' % db, uri=True)
    count = conn.execute('SELECT COUNT(*) FROM session_model_usage').fetchone()[0]
    conn.close()
    assert count == 3


def test_default_profiles_present():
    adapter = HermesAdapter()
    assert set(adapter.profiles) == {'atlas', 'kim', 'quinn'}
    assert adapter.name == 'Hermes'


def test_activity_fresh_last_seen_is_active(tmp_path):
    db = tmp_path / 'atlas.db'
    _make_db(str(db), last_seen=time.time() - 5)  # 5s ago -> within 120s
    act = HermesAdapter({'atlas': str(db)}).activity()
    assert set(act) == {'atlas'}
    assert act['atlas']['active'] is True
    assert act['atlas']['last_seen'] is not None


def test_activity_old_last_seen_is_inactive(tmp_path):
    db = tmp_path / 'kim.db'
    _make_db(str(db), last_seen=time.time() - 5000)  # well beyond 120s
    act = HermesAdapter({'kim': str(db)}).activity()
    assert act['kim']['active'] is False


def test_activity_null_last_seen_is_inactive(tmp_path):
    db = tmp_path / 'quinn.db'
    _make_db(str(db), last_seen=None)
    act = HermesAdapter({'quinn': str(db)}).activity()
    assert act['quinn']['last_seen'] is None
    assert act['quinn']['active'] is False


def test_activity_missing_db_is_omitted(tmp_path):
    db = tmp_path / 'atlas.db'
    _make_db(str(db), last_seen=time.time())
    act = HermesAdapter({
        'atlas': str(db),
        'kim': str(tmp_path / 'nope.db'),
    }).activity()
    assert set(act) == {'atlas'}
