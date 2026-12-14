# Agent workflows and roster boundaries

[Portfolio overview](../README.md#agent-ecosystem) · [Platform status](../PROJECT_STATUS.md) · [Registry](registry/README.md) · [Roles](roles/README.md) · [Runtimes](runtimes/README.md) · [Planned roles](planned-agents/README.md)

## Ownership and the handoff contract

The four configured operational agents are Ava (OpenClaw) and Atlas, Kim and Quinn (Hermes Agent). Ava is the designated planning, dispatch and review coordinator. Atlas owns shared infrastructure but does not self-dispatch research or modify specialist runtimes without approval. Kim owns pipeline and release decisions. Quinn owns replay, simulation and technical validation. The human supervisor controls protected changes and final scope.

The earlier system connected Ava's requests to local, per-profile Hermes handoffs. The bridge claimed work, passed acceptance criteria and backlog references, recorded outcomes, and treated a review transport error as pending review rather than as an approval or a rejection. A review retry did not consume an implementation attempt. The earlier automatic gateway and delegation timers are paused; a readable profile or a Plane work item does not establish that the bridge will deliver or execute work today.

A separate real handoff illustrates the boundary without depending on dispatch: Quinn documented input requirements, Atlas established a scoped worker and export, and Kim checked provenance and recorded the release. The related research gates remain distinct from the ability to read the snapshot. See the [release case study](../engineering/case-studies/controlled-data-release.md).

Plane is the backlog; the shared knowledge vault preserves handoffs and rationale; Git owns technical change history; ACC represents operational state and selected audit information. No one of these systems acts as all four.

## Planning inventory

The original planning table "Agentenliste BOSGAME M5" of December 12, 2026 contains 21 entries in total: four existing agents, fifteen planned roles and two open system components. Four of the planned roles remain part of the private planning and are not published here, so the public overview covers **four existing agents, eleven planned roles and two open system components**.

| Classification | Public count | What the record supports | Detail |
| --- | --- | --- | --- |
| Existing agents | 4 | Configured runtime profiles with defined roles. The planning table carried them as active, which is not the same as current runtime status. | [Registry](registry/README.md) |
| Planned roles | 11 | Documented intent with a planning-stage framework column. No deployment and no approved roster entry. | [Planned roles](planned-agents/README.md#planned-roles) |
| Open system components | 2 | Kev as a decision layer and Amalia as an orchestrator / model router. Whether either becomes a separate agent is undetermined, and neither is counted as an existing agent. | [Open system components](planned-agents/README.md#open-system-components) |
| Undecided consolidations | 2 proposals | Evaluator with Reviewer, and Home & Devices with Atlas. Recorded as proposals, not as agreed implementation. | [Planned roles](planned-agents/README.md#planned-roles) |
| Planned platform components | not an agent count | Durable queue, Task API, runtime adapters, agent communication, routing, capacity scheduling, policy, evaluation and shared audit. These are components, not agent slots. | [Roadmap](../ROADMAP.md) |

Role templates held in the shared vault for topics such as local AI, career support, certification, maker/hardware and study support come from a separate corpus. They are documents, not deployed agents, and they are not matched to the planning table's rows. The 21-entry figure refers to this planning table alone. It is unrelated to the four-entry live registry, to the vault's knowledge-validation backlog item, and to any count of validator findings.
