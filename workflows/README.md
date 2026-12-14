# Agent workflows and validation practice

[Portfolio overview](../README.md) · [Agent workflows and handoff contract](../agents/workflows-and-roster.md) · [Control center](../control-center/README.md)

How work actually moves between a human supervisor and four specialist agents, and what counts as evidence that it moved correctly.

## The handoff contract

Every handoff carries three things: an owner, a requested result, and the acceptance evidence that will decide whether it is done. A handoff without the third is a request, not a task, because nobody can later say whether it succeeded.

The earlier automated bridge encoded this in its state machine, and two of its decisions are worth keeping:

**A failed review transport is "pending review", not a verdict.** If the reviewing step could not be reached, the work is neither approved nor rejected. Collapsing an unreachable reviewer into either outcome is how automated pipelines silently approve unreviewed work.

**A review retry does not consume an implementation attempt.** Retrying the judgement is not the same as retrying the work, so the two counters are separate.

That bridge and its delegation timers are currently paused. The contract it encoded is still how handoffs are done; the automation that executed it is not running.

## Separation of systems of record

| System | Question it answers | What it is **not** |
| --- | --- | --- |
| Plane | What needs to be done? | Not a record of what happened |
| Obsidian vault | What do we know, and why? | Not an execution engine |
| Git | What changed? | Not a task tracker |
| ACC | What is happening operationally? | Not a controller |

No single system plays all four roles, and deliberately so. A backlog item is not an execution request, and an operational observation does not start a run.

## Evidence categories that are kept apart

This distinction runs through the whole portfolio and is the main reason its status claims are narrow:

| Category | What it establishes | What it does not |
| --- | --- | --- |
| Fixture pass | The implementation behaves correctly on controlled inputs | Nothing about real historical data |
| Acceptance test | A specific stated criterion held on a specific date | Nothing about today |
| Running service | The service answered within the checked scope | Nothing about the work it would perform |
| Data-owner approval | A named consumer may use a named dataset | Nothing about technical access currently existing |

A permission check answers what an identity *can* do. A release gate answers what it *may* use. Neither proves isolation of an entire agent runtime.

## Data isolation, as actually verified

The read-only research release is the worked example. A dedicated unprivileged worker identity reads a read-only snapshot through a root-owned wrapper; results may be written only to a separate results location, never into the canonical source tree. Acceptance ran under the worker identity and exercised permitted reads alongside denied writes without altering canonical data.

The honest boundary is stated in the release record itself: the worker is isolated, the agent runtimes are not, because they run under the supervising user's account. Persistence of the mount across reboot was never exercised. See the [release case study](../engineering/case-studies/controlled-data-release.md).

## Reproducibility as an acceptance criterion

Three different notions of "it works again" are used, and they are not interchangeable: a repeat Ansible run that reports no changes, a deterministic replay that produces byte-identical artifacts, and a regression suite that passes on fixed inputs. Each is recorded against the specific run that produced it, with its date and scope, rather than being generalised into a claim that the platform is reproducible.
