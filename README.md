# AI Engineering Platform — Multi-Agent Systems & Distributed Infrastructure

**Active Development / Work in Progress**

## Project Overview and Vision

I designed and operate a self-hosted AI engineering platform across four physical machines. It supports AI-assisted software development, quantitative research and home automation. Specialized agents work within defined roles; local and external models sit behind an inference gateway; Git and Ansible make shared services reproducible; and centralized telemetry gives me an operator view of the platform rather than isolated service dashboards.

The long-term goal is an integrated multi-agent platform where a work request, its execution, the evidence it produces and its human approval are separately traceable. The Agent Control Center (ACC) is the operations console for that platform. It is one component alongside deployment, inference, knowledge and task management, and controlled research workflows.

## My Role and AI-Assisted Engineering Workflow

I own the system architecture, requirements, project goals and technology choices. I coordinate the specialist agents, define their responsibilities and the boundaries on credentials, shared resources and protected actions, review results against acceptance criteria, and decide what is ready for human approval. I do not present agent-written implementations or agent-run tests as work I performed personally.

Atlas implemented and validated infrastructure changes and operational integrations. Kim built the data pipeline and decision diagnostics and independently validated a scoped data release. Quinn implemented and tested simulation and replay tooling. Ava's historical role was to route work and coordinate reviews. Every handoff carries an owner, a requested result and acceptance evidence: in the read-only research release I set the collaboration boundary, Atlas built the isolation, Kim approved the data, and Quinn supplied the consumer requirements.

## Current Architecture

**AS-IS — functional view, December 14, 2026.** Dashed links denote historically demonstrated interactions, not current dispatch, worker availability or a new inference test. [Architecture notes](architecture/current-architecture.md) · [Planned architecture](architecture/target-architecture.md)

```mermaid
flowchart TB
    H["Human supervisor"]
    GIT["Git + Ansible<br/>Compose, SOPS + age"]
    EXT["External LLM providers"]
    subgraph M5["BOSGAME M5 · AI hub"]
        A["Ava · OpenClaw<br/>automatic dispatch paused"]
        AT["Atlas · Hermes Agent"]
        K["Kim · Hermes Agent"]
        Q["Quinn · Hermes Agent"]
        L["LiteLLM"]
        O["Ollama"]
        ACC["Agent Control Center<br/>dashboard + 3D office view"]
        KB["Shared knowledge vault"]
    end
    subgraph T430["ThinkPad T430 · operations"]
        PL["Plane backlog"]
        P["Prometheus"]
        GR["Grafana"]
        KI["Two-display kiosk"]
        GR --> KI
        AL["Alertmanager"]
    end
    subgraph PI["Raspberry Pi 4 · IoT"]
        Z["Zigbee2MQTT"] -->|device messages| MQ["Mosquitto / MQTT"] --> HA["Home Assistant"]
        E["ESPHome meters"] --> HA
        W["Ansible-managed wake sender"]
    end
    subgraph GPU["GPU worker · Windows"]
        GW["ComfyUI and remote GPU workloads"]
    end
    H -->|scope and approval| PL
    H -->|inspect| ACC
    H --> GIT -->|managed deployment| HA
    AT -->|infrastructure work| GIT
    AT -->|runbooks and evidence| KB
    K -->|release evidence| KB
    Q -->|research handoffs| KB
    A -. historical dispatch .-> K
    A -. historical dispatch .-> Q
    ACC -. historical work-item creation .-> PL
    A -. historical inference integration .-> L
    L -->|local route| O
    L -->|configured external routes| EXT
    L -->|metrics| P
    HA -->|metrics| P
    P --> GR
    P --> AL
    P -->|host and energy metrics| ACC
    ACC -->|office display| KI
    W -. S3 wake verified historically .-> GW
    classDef paused fill:#fef3c7,stroke:#b45309,color:#422006
    class A paused
```

![The deployed 3D office view of the Agent Control Center, captured live from the running system. Each machine has a floor zone and rack, each agent a workstation, and state shows through posture, screen colour, floor ring and nameplate. It reads the same operational snapshot as the dashboard instead of building its own inventory. At capture time Atlas was working, Kim and Quinn idle, Ava's runtime offline and the GPU worker unreachable.](assets/screenshots/acc-3d-office.png)

This is the platform's own console reading live state, not an illustration. The deployed interface is German-language, so its labels differ from this documentation's wording.

## Hardware and Distributed Infrastructure

| Node | Responsibilities and integrated services |
| --- | --- |
| **BOSGAME M5 — AMD Ryzen AI Max+ 395, 128 GB RAM** | AI hub and workstation: Hermes Agent, OpenClaw, Ollama, LiteLLM with PostgreSQL, ACC, and the shared Obsidian knowledge vault. |
| **ThinkPad T430** | Independent operations node: Prometheus, Grafana, Alertmanager, ntfy notification integration, Plane, and a dual-display Grafana/ACC kiosk. |
| **Raspberry Pi 4** | USB-SSD IoT and automation node: Home Assistant, Zigbee2MQTT, Mosquitto, separate Runtipi apps, ESPHome energy integration, and the GPU wake sender. |
| **GPU worker — AMD Ryzen 9 5900X, AMD Radeon RX 6900 XT** | Windows remote-compute node for GPU workloads such as ComfyUI. The Pi sends the wake packet; automatic demand scheduling belongs to the target architecture. |

Separating compute from operations keeps monitoring and the backlog available independently of GPU workloads. The Pi keeps the MQTT and radio path close to the devices; the M5 hosts the agent and inference services. Tailscale and SSH connect the administrative plane; Ansible and Docker Compose deploy from Git, SOPS with age protects versioned secrets, and verified backups precede disruptive changes.

The platform integrates tools such as Ansible, Prometheus, Home Assistant, Ollama, LiteLLM and Three.js. Our engineering work is in the deployment and recovery roles, telemetry adapters, agent handoffs, control boundaries, data-release workflow and ACC integration; it claims no authorship of the upstream tools.

## Agent Ecosystem

| Agent | Runtime | Responsibility |
| --- | --- | --- |
| **Ava** | OpenClaw | Personal assistance and project coordination: prioritization, task planning, dispatch and review coordination. Automatic dispatch is paused. |
| **Atlas** | Hermes Agent | Infrastructure, monitoring, automation and systems management: hosts and services, networking, Ansible, Docker, Home Assistant, backup and recovery. Owns shared technical infrastructure; does not orchestrate Kim or Quinn or make unapproved changes to their work. |
| **Kim** | Hermes Agent | Data engineering, historical pipelines, data quality and provenance, strategy research, regression checks and dataset releases. |
| **Quinn** | Hermes Agent | Quantitative research, simulation, repeatable backtesting, MQL4 / MetaTrader 4 tooling and technical validation. |

The earlier integration passed work from Ava into scoped Hermes handoffs for Kim and Quinn, with reviews and retries held in distinct states. Research validation and data release stay with their specialists, and human approval governs protected actions.

Beyond these four, the public planning covers **eleven planned roles** — Researcher, Writer, Designer, News, Academic Research, Crawler, Reverse Engineering, Reviewer, Librarian, Evaluator and Home & Devices — and **two open system components**: Kev as a decision layer and Amalia as an orchestrator / model router. The Crawler is planned as a Python/Scrapy system role with no LLM agent, and two consolidations remain undecided. Planned roles are documented intent, not deployments.

[Registry](agents/registry/README.md) · [Roles](agents/roles/README.md) · [Runtimes](agents/runtimes/README.md) · [Planned roles and open components](agents/planned-agents/README.md) · [Workflows and handoff contract](agents/workflows-and-roster.md)

Plane, the Obsidian vault, Git and the ACC answer four different questions — what needs doing, what we know and why, what changed, and what is happening operationally — and no one of them plays all four roles. [How that works in practice](workflows/README.md)

## Local AI and Inference Infrastructure

Hermes Agent and OpenClaw govern agent sessions and workflow behavior. Ollama runs local models; LiteLLM provides a common model API with local and external routes. The configured examples span compact OpenAI GPT generation through OpenRouter, Qwen3 embeddings, and Qwen3.6 local generation. The M5 supplies local compute and model memory; the Windows GPU worker is a separate ComfyUI compute resource rather than a pooled Ollama backend. Prometheus scrapes LiteLLM metrics alongside hosts and IoT.

Runtime and serving backend are replaceable at different seams: a runtime defines how an agent handles tools, sessions and workflow state; a backend returns inference. The gateway between them standardizes provider and model selection in one place. The earlier Ava integration used separate dispatch and review routes with a scoped fallback chain, extending toward policy-aware selection, tested fallback and capacity controls. [Inference design and evidence](inference/model-gateway.md)

## Agent Control Center

FastAPI and a separate collector supply an operational state snapshot; Server-Sent Events deliver changes to the React and TypeScript frontend. The Agent Registry, Task Ledger view, resource and model views and live telemetry each present part of that state. The Three.js **3D office view** consumes the same exported state and event stream rather than building a second inventory, so neither view can show a different inventory or a different reading of one snapshot. Two clients can still be a moment apart mid-update; what is ruled out is structural disagreement, not transient skew. Ansible deploys versioned assets before switching the HTML entry point, keeping a rollback path.

![The deployed Agent Control Center overview: four configured agents with live runtime status, host CPU and memory from the shared snapshot, and the active-task area. Captured from the running system; energy and token panels were cropped and the host account string redacted.](assets/screenshots/acc-overview.png)

![The ACC nodes view: all four compute nodes with utilisation, uptime and reachability from the same state model. The GPU worker is reported unreachable with no telemetry — the observed state and nothing more, since absent telemetry cannot distinguish a machine that is off, asleep, awake without network, or simply unresponsive.](assets/screenshots/acc-nodes.png)

All three captures are of the real deployment, not reconstructions; see [provenance and redaction](assets/screenshots/README.md). Earlier acceptance verified a scoped Plane work-item action and an audited service action, each tested separately from state readback. [ACC engineering case](engineering/case-studies/agent-control-center.md) · [Code extracts](control-center/README.md)

## Engineering Highlights

- **Change control:** verified backups, targeted deployments and real second-run idempotence checks.
- **Evidence discipline:** access tests stay separate from data authorization, fixtures from historical validation, and diagnostics from performance.

Reviewed extracts accompany the write-ups: [infrastructure](infrastructure/README.md), [observability](observability/README.md), [ACC code including the 3D office](control-center/README.md), [agent workflows](workflows/README.md). They are excerpts from a private installation, not a deployable platform; identifiers are redacted in place.

## Engineering Case Studies

1. **Reproducible infrastructure.** Mosquitto, Zigbee2MQTT and Home Assistant run under Ansible and Docker Compose, with a separate platform for independent apps. SOPS and age protect secrets in Git; targeted repeat runs returned `changed=0`. [Read the case](engineering/case-studies/reproducible-infrastructure.md)
2. **Raspberry Pi recovery.** Atlas verified a disk image and restored boot files matching the installed system, resuming the original Zigbee2MQTT deployment instead of recreating its network. The Pi booted from SSD, the bridge came online, the repeat play converged. [Read the case](engineering/case-studies/raspberry-pi-recovery.md)
3. **On-demand GPU computing.** Atlas tested wake over a USB Wi-Fi adapter using quiet control intervals, Windows power events and SSH readback. The deployed Pi sender woke the worker in about four seconds, SSH in about eleven. Only S3 wake is verified. [Read the case](engineering/case-studies/on-demand-gpu-computing.md)
4. **Distributed observability.** The T430 collects five Prometheus targets, shows host and energy signals in Grafana and routes alerts via Alertmanager. Atlas built the dual-display kiosk and fixed its output mapping when connector enumeration changed. Five of five targets were up. [Read the case](engineering/case-studies/distributed-observability.md)
5. **Agent Control Center.** FastAPI and SSE feed a React/TypeScript dashboard and a Three.js office view from the same operational state. Atlas integrated the runtime and telemetry adapters and deployed versioned assets with a rollback path. [Read the case](engineering/case-studies/agent-control-center.md)
6. **Controlled data release.** A dedicated unprivileged worker and a read-only SquashFS snapshot avoided altering source permissions; all 28 access checks matched expectations. Kim independently verified 112,358 listed files and 15 of 15 own probes, then approved 18 of 139 candidate data partitions. [Read the case](engineering/case-studies/controlled-data-release.md)
7. **Energy monitoring and protection.** ESPHome and Home Assistant feed power and energy data to Prometheus and Grafana. The case includes live screenshots of room sensors, smart-plug power traces and a 3D printer's energy counter. Policy forbids switching off infrastructure supplies, and a safeguard reacts if one goes off; the controlled-load path needs human approval and a fresh power check. [Read the case](engineering/case-studies/energy-monitoring-and-protection.md)
8. **Research pipeline diagnostics.** Kim replayed a fixed baseline on provenance-checked historical inputs. All 4,656 evaluations returned `HOLD`: 3,977 stopped at the first mandatory gate, 679 at the second. That located where to debug the decision process, not how it would perform. [Read the case](engineering/case-studies/research-pipeline-diagnostics.md)

## Current Implementation Status

| Component | Status on December 14, 2026 | Evidence boundary |
| --- | --- | --- |
| IoT, observability, Plane and ACC | Live | Core IoT healthy; five of five Prometheus targets up; ACC live-state readback. |
| Ollama and LiteLLM | Live | Services active and gateway scraped; not a new inference or fallback test. |
| Ava automatic dispatch | Paused | OpenClaw gateway and both delegation timers disabled. |
| GPU wake sender | Historically Verified | Two controlled S3 tests; no new wake test. |
| Read-only data release | **Blocked** for operational access | The scoped approval still binds that snapshot and worker, but the mount was inactive. |
| Multi-symbol replay | Verified for fixtures | Historical execution remains Blocked on its readiness and data gates. |
| Common execution, agent expansion, GPU scheduling | Planned | Target architecture, not deployment. |

[Full platform matrix and definitions](PROJECT_STATUS.md)

## Development Roadmap

| Priority | Focus |
| --- | --- |
| **1 — Core Platform and Agent Orchestration** | ACC core, versioned Task API, durable queue, agent registry, runtime adapters, reliable handoffs, controlled reactivation of Ava's dispatch, permissions, audit and human approvals. The agent count is not expanded before this works. |
| **2 — AI Infrastructure and Distributed Computing** | Local and external model infrastructure, routing, evaluation and fallback; GPU scheduling, Wake-on-LAN integration, resource and energy management. |
| **3 — Agent Ecosystem and Engineering Automation** | Agent team expansion, specialized roles, shared knowledge management, automated engineering, data engineering, research and simulation. |
| **Cross-phase** | Security, data protection, agent isolation, least privilege, observability, backup and recovery, human-in-the-loop and quality control. |

The eight documented development areas are mapped onto these priorities, and detail ordering that has not been decided stays explicitly unprioritized. [Roadmap, priorities and TO-BE design](ROADMAP.md)

## Security and Privacy

This portfolio describes the platform without publishing operational identifiers, private data, power-supply mappings, access material or strategy details. Read-only visibility, action authority and data release are separate controls. Real source excerpts and UI captures require a separate provenance, rights and privacy review before publication. [Security and disclosure boundaries](SECURITY.md)

## Known Limitations

- The ACC Task Ledger is a view, not a durable execution queue. The office view starts no jobs, legacy task-mutation endpoints are demonstration-only, and no general execution API or automatic dispatch is deployed.
- Gateway liveness is not a per-provider test. Routing and fallback evidence is scoped to the earlier Ava path and establishes nothing about cross-runtime routing or provider availability today.
- Only S3 wake has been verified, and demand scheduling is not deployed.
- The export mount was inactive, so operational access is Blocked. The approved worker and snapshot scope establishes no broader runtime isolation, no persistence after reboot and no authorization for other datasets or execution paths.
- Worker-level isolation was verified for one unprivileged identity and one export. It does not isolate the agent runtimes, which run under the supervising user's account.
- Service and scrape checks do not replace restore drills, end-to-end notification checks or reacceptance of dispatch. The protected-outlet safeguard is reactive, not a hardware interlock.
- Replay fixtures and development diagnostics establish no historical performance or out-of-sample results.
- Planned roles and open components are documented intent, not approved roster entries or framework decisions.
