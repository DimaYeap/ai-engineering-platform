# Agent registry — existing runtime profiles

[Agent workflows and boundaries](../workflows-and-roster.md) · [Planned agents](../planned-agents/README.md) · [Runtimes](../runtimes/README.md) · [Platform status](../../PROJECT_STATUS.md)

Four agents exist as configured runtime profiles and appear as the four entries in the Agent Control Center registry. "Existing" here means a configured profile with a defined role, not a process executing work at any given moment.

| Agent | Role | Framework / runtime |
| --- | --- | --- |
| **Ava** | Personal assistance, project coordination, planning and dispatch | OpenClaw |
| **Atlas** | Infrastructure, monitoring, automation and systems management | Hermes Agent |
| **Kim** | Data engineering, data pipelines, strategy research and data releases | Hermes Agent |
| **Quinn** | Quantitative research, simulation, backtesting and validation | Hermes Agent |

## Planning status versus runtime status

The December 12, 2026 planning table carried all four as active entries. That is a planning classification and is not the same as current runtime status. On the December 14, 2026 reference date:

- The three Hermes Agent profiles were observable in the registry and activity readback. Profile availability does not imply a running task.
- Ava's OpenClaw service and both delegation timers were inactive and disabled, so automatic dispatch was paused. A separate reachable gateway does not establish a replacement dispatch workflow.

See the [platform status matrix](../../PROJECT_STATUS.md) for the per-component evidence boundary behind each of these statements.

## Registry semantics

The registry describes who exists and what each agent is responsible for. It does not describe eligibility for a given task, authority over protected actions, or availability of an execution path. Those are separate controls:

| Question | Answered by |
| --- | --- |
| Which agents exist and what do they own? | This registry |
| What may an agent read or change? | Permission boundaries and human approval, see [SECURITY.md](../../SECURITY.md) |
| Can work actually be dispatched right now? | Operating status of the dispatch path, see [PROJECT_STATUS.md](../../PROJECT_STATUS.md) |
| What capability contract would a future runtime adapter honour? | Target design, see [ROADMAP.md](../../ROADMAP.md#priority-1--core-platform-and-agent-orchestration) |

A machine-readable capability registry with versioned capability contracts is part of the target architecture, not of the deployed baseline.
