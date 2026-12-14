# Agent registry and availability

| Function | Responsibility | Evidence boundary |
|---|---|---|
| Dispatch coordination | Planning, decomposition and review coordination | Historical workflow; no current end-to-end dispatch claim |
| Infrastructure | Observability and guarded operations | Live monitoring was checked separately from control actions |
| Data engineering | Ingestion, provenance and regression checks | Private implementation and test artifacts were reviewed |
| Validation | Simulation, replay and regression checks | Private replay and acceptance artifacts were reviewed |

Working and idle are observation states, not proof of task completion. An installed runtime is not an execution adapter. This is a functional summary, not a row-by-row deployment inventory.

Planning documents also propose triage, evidence review and knowledge curation roles. No deployed ACC runtime binding was verified for those proposals. Role templates are not evidence of live agents.
