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
| 3D office view | [`frontend/office/office.js`](frontend/office/office.js), [`OfficeView.tsx`](frontend/office/OfficeView.tsx), [`office.css`](frontend/office/office.css), [`office.d.ts`](frontend/office/office.d.ts), and Three.js vendored under MIT in [`frontend/office/vendor/three/`](frontend/office/vendor/three/) |
| Test | [`tests/test_hermes_adapter.py`](tests/test_hermes_adapter.py) |

## One state, two views

The design decision that shapes everything else is that the 3D office view does not build its own agent inventory. It consumes the same exported state and the same event stream as the dashboard. Two views that each assemble their own picture will disagree eventually, and an operator cannot tell which one is wrong. Sharing one read model removes that class of disagreement: both views render the same snapshot, with the same fields and the same unavailability handling. It does not make them frame-synchronous — two clients can be a moment apart while an update propagates, and a reconnecting client catches up on the next full snapshot.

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
| The application factory, configuration module and control routes | They contain host addresses, token handling and the request-source authorization logic. Publishing the exact authorization internals would disclose exploitable detail. |
| The demonstration module and legacy task-mutation handlers | Not representative of the real service; the legacy mutation endpoints are demonstration-only in live mode. |
| Further adapters and two further tests | Their imports depend on the unpublished configuration module and adapters, so publishing them would ship tests that cannot run. |

Host addresses, agent state-database paths and Home Assistant entity identifiers are replaced by angle-bracket placeholders throughout.

## The 3D office view

The scene is procedural: the room, desks, racks and agent figures are built from Three.js primitives, with no external model, texture or font and no network loading. Agent state is expressed through posture, screen colour, a floor ring and a nameplate, and machine zones carry their own racks. `OfficeView.tsx` maps the shared state model onto those visual states and renders the nameplates as HTML overlaid on the canvas, which is why the view needs no font asset.

The scene was generated with Claude at the project owner's direction and integrated by Atlas; that attribution is in each file header, and the [decision record](../engineering/architecture-decisions/3d-office-renderer-provenance.md) carries the full provenance and licence review. Three.js is vendored locally under MIT with its licence retained verbatim.

The deployed interface is German-language. The code is published exactly as deployed rather than translated, because a translated copy would no longer be the thing that runs.

## Reproducing the published test

The one published test is genuinely runnable against the published extracts:

```bash
cd control-center
python3 -m pip install -r requirements-test.txt
python3 -m pytest tests -q
```

It passes ten cases covering the Hermes adapter's read behaviour. The dependencies are listed in [`requirements-test.txt`](requirements-test.txt); on a stock interpreter without them the command fails with `No module named pytest`, so the install step is not optional. This test is not run by the repository's CI workflow, which checks documentation integrity only.

No other published extract is independently runnable, and this directory as a whole is not a deployable service.
