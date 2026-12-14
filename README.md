# Agent Control Center

![Status: Work in progress; public examples: offline](docs/portfolio-badges.svg)

**AI agent infrastructure · Runtime observability · Human-in-the-loop workflows**

ACC makes a multi-agent environment inspectable: which agents are available, how current their telemetry is, and what actually happened to a task. The deployed baseline combines live telemetry, a configured agent registry and a task ledger. The public portfolio pairs that engineering evidence with an offline dashboard and a runnable role-handoff example.

**Status: Active Development / Work in Progress.** Cross-runtime execution is the next objective, not a feature of the deployed baseline.

**Deployed stack:** Python · FastAPI · SQLite · React · TypeScript · Server-Sent Events · Prometheus · Ollama · LiteLLM · Plane. **Runtime environment:** Hermes Agent and OpenClaw have both been used; their availability is tracked separately.

[Dashboard demo](examples/dashboard.html) · [Run the workflow](#run-the-offline-workflow) · [Engineering case studies](docs/case-studies.md) · [Status matrix](PROJECT_STATUS.md)

## Engineering highlights

| Capability | What was built and checked |
|---|---|
| **Observe without guessing** | Live snapshots combine agent activity, host telemetry and model inventory. Missing or stale measurements are not interpreted as zero load or confirmed shutdown. |
| **Separate planning from execution** | A config-backed agent registry describes monitored agents, and a SQLite task ledger records intent and state. The ledger does not start agent processes. |
| **Verify effects at the destination** | Historical acceptance read a created work item and its assignment back from the backlog, instead of treating an API response as proof that the intended change took effect. |
| **Keep authority explicit** | Selected operational actions were historically tested with allowed and denied outcomes. Role boundaries and different profiles do not establish OS-level isolation. |

## Architecture at a glance

```mermaid
flowchart LR
    S[Runtime and resource signals] --> C[Read-only collection]
    C --> A[ACC state API]
    R[Agent registry] --> A
    A -->|Snapshots and SSE| D[Dashboard]
    T[Task ledger] -.->|Next: execution contract| Q[Durable queue and runtime adapters]
    classDef built fill:#dbeafe,stroke:#1d4ed8,color:#172554
    classDef next fill:#fef3c7,stroke:#92400e,color:#451a03,stroke-dasharray: 5 4
    class S,C,A,R,D,T built
    class Q next
```

Blue: implemented for the stated scope. Dashed amber: planned. The deployed dashboard also has an optional read-only 3D view; its production renderer is not included in this export. Historical delegation is distinct from current execution. [Current state](docs/current-state.md) · [Detailed diagrams](diagrams/architecture.md) · [Agent roles](docs/agent-registry.md)

## Dashboard preview

![Offline ACC dashboard showing a synthetic registry, resource readings and a task awaiting approval](docs/screenshots/dashboard-desktop.png)

**Synthetic reconstruction, not a production screenshot.** Open [dashboard.html](examples/dashboard.html) in a browser from a local checkout. The page has no scripts or network dependencies. [Mobile screenshot](docs/screenshots/dashboard-mobile.png)

## Run the offline workflow

```sh
python3 -B -m examples.workflow
python3 -B -m examples.workflow --decision approve
python3 -B -m examples.workflow --decision approve --inject-error
python3 -B -m examples.snapshot
python3 -B -m unittest discover -s tests -v
```

The new demonstration creates a task, selects a worker from a fixed registry, checks the result using a separate reviewer role, and records the user-selected approval or rejection in a JSON ledger. Without a decision the task stays at `awaiting_approval`; a validation failure never reaches approval. This is a deterministic role simulation using the Python standard library: no LLM, account, credentials, API or deployment required.

## My role and technical decisions

I designed the project and am responsible for engineering scope and release decisions. I chose to keep the backlog distinct from execution, treat telemetry freshness as data, and require destination readback when validating integration effects. I own the boundaries for operational tests, access controls and publication. AI agents supported implementation, infrastructure, validation and documentation within assigned roles; their output is evidence to review, not human sign-off.

## Next development steps

1. Version the task and event contracts and demonstrate durable leasing and recovery.
2. Add one runtime adapter and test capability checks, authorization and failure handling end to end.
3. Evaluate routing and recovery before adding more frameworks or workloads.

[Roadmap](ROADMAP.md) · [Validation scope](docs/validation.md) · [Security design](docs/security-design.md)
