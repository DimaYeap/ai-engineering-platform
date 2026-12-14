# Agent Control Center: one live state, two views

[Portfolio overview](../../README.md#engineering-case-studies) · [Platform status](../../PROJECT_STATUS.md)

## Problem

Agent runtime activity, host metrics, energy readings, and tasks come from different systems. Operators need a shared view without turning a dashboard into an implicit controller.

## Engineering Decision

We used a central collector and a shared state snapshot, kept backlog authority in Plane, and separated observation from restricted actions. We kept both the dashboard and the office on the same state model.

## Implementation

FastAPI exposes the state and a Server-Sent Events stream. React and TypeScript render the Agent Registry, resources, models and task views; the Three.js 3D office view maps the same agent and host state into the scene. The underlying Task Ledger is a view onto that state, not a worker queue. For deployment, Ansible installs versioned assets first and switches the HTML entry point last; prior assets and an entry-point backup remain available for rollback.

## Agent Contributions

Atlas connected the Prometheus and runtime read adapters, worked on registry and state behavior, and integrated the real 3D office view with the deployed frontend and T430 kiosk. Atlas also implemented and tested the restricted Plane work-item path and audited service action. The existing room renderer was reused rather than authored for this project. Its origin and asset rights are assessed separately from the integration described here, and the outcome of that review is recorded in [a decision record](../architecture-decisions/3d-office-renderer-provenance.md).

## My Role

I defined the scope of the operator view, the control boundaries and the acceptance constraints; I reviewed what the evidence established versus what remained design work.

## Validation and Results

The December 14 baseline showed the live backend and collector, four registry agents, and the deployed 3D office view. Earlier acceptance verified a Plane work item assigned to Ava and an audited Grafana restart. Neither confirms current agent dispatch or a general execution API, and the legacy task-mutation endpoints are demonstration-only in live mode.

## Lessons Learned

Reuse the same read model across views, but keep backlog work, telemetry, audit and execution requests separately verifiable.

## Next Steps

The roadmap proposes a versioned Task API and scoped adapters with explicit review and audit. The deployed dashboard is not a substitute for that work.
