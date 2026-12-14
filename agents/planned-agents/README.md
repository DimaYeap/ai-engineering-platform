# Planned agent roles and open system components

[Agent registry](../registry/README.md) · [Roles](../roles/README.md) · [Runtimes](../runtimes/README.md) · [Roadmap](../../ROADMAP.md)

This page records the public part of the agent planning taken from the original planning table **"Agentenliste BOSGAME M5", December 12, 2026**. Nothing on this page is deployed. Each row is documented intent, and the framework column reflects the planning state at that date rather than a binding implementation decision.

The public overview consists of **four existing agents, eleven planned roles and two open system components**. A further set of planned roles remains private and is deliberately not listed here, so the public count is smaller than the original table's 21 entries.

## Planned roles

| Role | Responsibility | Framework / runtime — planned | Execution | Note |
| --- | --- | --- | --- | --- |
| **Researcher** | Research and information gathering | Hermes | On demand | — |
| **Writer** | Texts and documentation | Hermes | On demand | — |
| **Designer** | Graphics and design | OpenClaw + ComfyUI | On demand | Image generation to be offloaded to the GPU worker |
| **News** | News and developments | OpenClaw + RSS/API | Scheduled | — |
| **Academic Research** | Academic research and long-form technical writing | Hermes | On demand | — |
| **Crawler** | Web crawling and data collection | Python/Scrapy, **not an LLM agent** | Scheduled | Planned technical system role without an LLM agent |
| **Reverse Engineering** | Analysis of own or explicitly authorized targets | Isolated runtime | On demand | Own or explicitly authorized targets only |
| **Reviewer** | Quality control and validation | Hermes | Task-driven | — |
| **Librarian** | Knowledge management in the shared vault | OpenClaw | Scheduled | — |
| **Evaluator** | Assessment of agent results | Open | Open | Merging with Reviewer has been proposed; **not decided** |
| **Home & Devices** | Smart home, hardware and 3D printing | Open | Open | Merging with Atlas has been proposed; **not decided** |

Two of these entries are role proposals whose scope overlaps existing or neighbouring responsibilities. The Evaluator/Reviewer and Home & Devices/Atlas consolidations are discussion items in the planning record. Neither has been decided, and neither is presented here as an agreed implementation.

## Open system components

These two entries are architectural components. Whether either becomes an agent in its own right has not been determined, and they are **not** counted as existing agents.

| Component | Intended function | Classification | Status |
| --- | --- | --- | --- |
| **Kev** | Decision layer — rules plus Kev | System component | Whether it becomes a separate agent is not yet determined |
| **Amalia** | Orchestrator / model router, open-source project | System component | Final role not yet determined |

Amalia appears in the roadmap as a possible model-routing component and Kev as a possible decision-layer component. Both appear there as options under evaluation, not as scheduled deliverables. See [Priority 2](../../ROADMAP.md#priority-2--ai-infrastructure-and-distributed-computing) and [Priority 3](../../ROADMAP.md#priority-3--agent-ecosystem-and-engineering-automation).

## How to read this page

Three categories are kept apart throughout this documentation and should not be merged when reading it:

| Category | Meaning | Where it is recorded |
| --- | --- | --- |
| Existing runtime profile | Configured agent with a defined role | [Agent registry](../registry/README.md) |
| Planned role | Documented intent, no deployment, no approved roster entry | This page |
| Open architecture decision | Component or assignment that has not been settled | This page and the [roadmap](../../ROADMAP.md) |

No additional framework assignments, execution modes, responsibilities or implementation states have been inferred beyond the rows above. Where the original planning record says "open", this documentation also says open.
