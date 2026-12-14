# Agent roles and ownership boundaries

[Agent registry](../registry/README.md) · [Planned roles](../planned-agents/README.md) · [Runtimes](../runtimes/README.md) · [Workflows and handoff contract](../workflows-and-roster.md)

A role defines what an agent owns, what it must not decide alone, and which evidence it is expected to produce. Roles are deliberately narrower than runtime capability: an agent that can technically read a system is not thereby authorized to change it.

## Existing roles

### Ava — coordination and dispatch

Owns prioritization, task breakdown, dispatch and review coordination. Ava proposes work from the backlog; she does not approve protected actions and does not override specialist ownership. Automatic dispatch is currently paused, so Ava's coordination role is documented and historically demonstrated rather than continuously running.

### Atlas — shared infrastructure

Owns hosts and services, networking, Ansible, Docker, monitoring, Home Assistant, backup and recovery. Atlas observes the status of the other runtimes read-only. Observation is explicitly not authority: Atlas does not orchestrate Kim or Quinn, does not modify their files, processes or runtimes without an explicit instruction, and routes findings that imply work for another agent back through coordination rather than acting on them.

### Kim — data engineering and release authority

Owns historical pipelines, data quality and provenance, research implementation, regression checks and dataset releases. Release authority sits with Kim as data owner. A technically working access path does not constitute a release, and Kim's approval is recorded independently of whoever built the access path.

### Quinn — quantitative research and validation

Owns replay, simulation, repeatable backtesting, MQL4 / MetaTrader 4 tooling and technical validation. Quinn specifies consumer-side input requirements and validates engine behaviour. Quinn does not grant himself data access and does not certify his own release gates.

## Separation of duties in practice

The controlled read-only data release is the clearest worked example of these boundaries, because four different parties each contributed exactly one thing:

| Party | Contribution | What it did **not** establish |
| --- | --- | --- |
| Human supervisor | Defined the permitted collaboration and the read-only requirement | Not a data release, and not a technical acceptance |
| Atlas | Built the dedicated worker identity and the read-only export, ran access acceptance | Not permission to use the data |
| Kim | Independently verified the exported content and provenance, recorded a scoped approval | Not a technical acceptance of Quinn's research model |
| Quinn | Documented the consumer-side input requirements | Not an authorization to read |

See the [release case study](../../engineering/case-studies/controlled-data-release.md) for the evidence behind each column.

## Role boundaries that stay open

Two proposed role consolidations are recorded in the planning material and remain undecided: Evaluator with Reviewer, and Home & Devices with Atlas. Both are listed under [planned roles](../planned-agents/README.md); neither is treated here as settled. Framework and staffing decisions for the planned roles likewise stay open until an approved roster exists.
