# Agent runtimes

[Agent registry](../registry/README.md) · [Roles](../roles/README.md) · [Planned roles](../planned-agents/README.md) · [Inference and model gateway](../../inference/model-gateway.md)

A runtime governs how an agent handles sessions, tools and workflow state. It is a separate concern from the model backend that answers an inference request, and from the orchestration layer that decides which agent should act. Keeping these three seams apart is what makes it possible to replace one without rebuilding the others.

## Deployed runtimes

| Runtime | Used by | What it provides | Evidence boundary on December 14, 2026 |
| --- | --- | --- | --- |
| **Hermes Agent** | Atlas, Kim, Quinn | Per-profile agent sessions, tool use, skills and persistent working records | Profiles observable in the registry and activity readback. Availability of a profile does not mean a task was running. |
| **OpenClaw** | Ava | Assistant runtime for planning, coordination and dispatch | Service and both delegation timers inactive and disabled, so automatic dispatch was paused. |

Planned roles reuse these two runtimes where the planning record says so, with two documented exceptions: the Crawler is planned as a Python/Scrapy system role with no LLM agent at all, and Reverse Engineering is planned for an isolated runtime because of the nature of the work. Those are recorded on the [planned roles](../planned-agents/README.md) page.

## Runtime, backend and orchestration

| Layer | Question it answers | Current implementation |
| --- | --- | --- |
| Runtime | How does an agent work — sessions, tools, workflow state? | Hermes Agent, OpenClaw |
| Model backend | What answers an inference request? | Ollama locally, external providers through the LiteLLM gateway |
| Orchestration | Who gets the work, under which policy, with which recovery? | Target architecture; the deployed baseline has scoped, historically demonstrated handoffs rather than a common execution platform |

Because the model gateway sits behind the runtime rather than inside it, provider and model selection can be standardized without making the workflow runner or the operator console responsible for external model access. See [inference design and evidence](../../inference/model-gateway.md).

## Runtime adapters

The target architecture introduces runtime adapters so that a task contract can be honoured by more than one runtime. An adapter would declare which actions a runtime can actually perform, and would be the place where denied actions, deduplication and result reconciliation are tested. No such adapter is deployed; the current integration connects specific paths rather than a general interface. This is tracked under [Priority 1](../../ROADMAP.md#priority-1--core-platform-and-agent-orchestration).

## Isolation boundary

Runtime separation is not the same as runtime isolation. The verified worker-level isolation from the data-release work applies to a dedicated unprivileged worker identity and one export; it does not isolate the agent runtimes themselves, which run under the supervising user's account. That distinction is stated wherever isolation is claimed, and the unverified part is listed under Known Limitations rather than implied to be solved.
