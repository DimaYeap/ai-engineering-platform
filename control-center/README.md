# Agent Control Center — original code extracts

[Portfolio overview](../README.md) · [ACC case study](../engineering/case-studies/agent-control-center.md) · [Platform status](../PROJECT_STATUS.md)

The ACC is the operations console for the platform: one shared state snapshot assembled from several systems, served to a dashboard and a 3D office view that both read the same model. The files here are reviewed extracts from the deployed service.

| Area | Files |
| --- | --- |
| State model and API contract | [`backend/state.py`](backend/state.py), [`backend/schemas.py`](backend/schemas.py), [`backend/db.py`](backend/db.py) |
| Read API and SSE | [`backend/sse_read_api.py`](backend/sse_read_api.py) |
| Telemetry adapters | [`backend/adapters/base.py`](backend/adapters/base.py), [`backend/adapters/prometheus/adapter.py`](backend/adapters/prometheus/adapter.py), [`backend/adapters/hermes/adapter.py`](backend/adapters/hermes/adapter.py) |
| Collector | [`collector/metrics.py`](collector/metrics.py) |
| Frontend state model | [`frontend/types.ts`](frontend/types.ts) |
| Test | [`tests/test_hermes_adapter.py`](tests/test_hermes_adapter.py) |

## One state, two views

The design decision that shapes everything else is that the 3D office view does not build its own agent inventory. It consumes the same exported state as the dashboard. Two views that each assemble their own picture will disagree eventually, and an operator cannot tell which one is wrong. Sharing the read model makes disagreement structurally impossible.

The same reasoning draws a hard line between observation and action. The Task Ledger is a view onto recorded state, not a worker queue, and nothing in the read path can start work.

## Server-Sent Events rather than polling

The published read surface is four routes: health, state, registry and the event stream. The stream is worth reading closely, because several decisions are compressed into a few lines.

The listener queue has `maxsize=1`. A slow or stalled client therefore cannot accumulate an unbounded backlog of snapshots; it gets the newest state it can keep up with. The loop sends a full snapshot rather than a delta, which makes a reconnecting client correct immediately with no replay protocol. A fifteen-second `wait_for` timeout emits an SSE comment as a heartbeat, so idle connections stay open through proxies that would otherwise time them out, and `retry: 3000` tells the browser how to reconnect. The queue is discarded in a `finally` block, so a disconnect cannot leak a listener. `allow_nan=False` makes the serializer fail loudly instead of emitting invalid JSON that a browser would silently reject.

## Adapters and the meaning of "unavailable"

Each source system sits behind an adapter with a common base. The base defines an explicit `Unavailable` condition, which matters more than it sounds: a dashboard that renders a missing reading as zero is actively misleading, because zero watts and "no measurement" are different facts. Unavailability is modelled, surfaced and displayed as such.

The Prometheus adapter reads host and energy series; the Hermes adapter reads agent activity from each profile's own state database, read-only. Neither adapter can write to the system it observes.

## What was excluded and why

| Excluded | Reason |
| --- | --- |
| The 3D office renderer and its scene | Rights review found the bundled Three.js dependency MIT-licensed and clear, and found that **no model, texture or font asset exists at all** — the room is generated from library primitives. What remains unresolved is the scene code's own lineage, so it stays unpublished. See the [decision record](../engineering/architecture-decisions/3d-office-renderer-provenance.md). No replacement renderer was built. |
| The application factory, configuration module and control routes | They contain host addresses, token handling and the request-source authorization logic. Publishing the exact authorization internals would disclose exploitable detail. |
| The demonstration module and legacy task-mutation handlers | Not representative of the real service; the legacy mutation endpoints are demonstration-only in live mode. |
| Further adapters and two further tests | Their imports depend on the unpublished configuration module and adapters, so publishing them would ship tests that cannot run. |

Host addresses, agent state-database paths and Home Assistant entity identifiers are replaced by angle-bracket placeholders throughout.

## Reproducing the published test

The one published test is genuinely runnable against the published extracts:

```bash
cd control-center
python3 -m pip install -r requirements-test.txt
python3 -m pytest tests -q
```

It passes ten cases covering the Hermes adapter's read behaviour. The dependencies are listed in [`requirements-test.txt`](requirements-test.txt); on a stock interpreter without them the command fails with `No module named pytest`, so the install step is not optional. This test is not run by the repository's CI workflow, which checks documentation integrity only.

No other published extract is independently runnable, and this directory as a whole is not a deployable service.
