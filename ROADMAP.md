# Platform roadmap

[Portfolio overview](README.md) · [Status and evidence](PROJECT_STATUS.md) · [Standalone target architecture](architecture/target-architecture.md)

The roadmap extends the deployed platform. It is an ordering of intent, not a schedule: there are no committed dates, and no technical dependencies beyond those stated in the design material. The three priorities below set the overall development sequence. Within a priority, **Not yet prioritized** means no verified ordering exists; where an order is stated, it comes from a scoped design or an explicit acceptance gate.

This is the technical platform roadmap. It is separate from the owner's personal study and examination planning.

## Priority 1 — Core Platform and Agent Orchestration

Build a dependable foundation for collaboration between the agents that already exist.

- ACC core
- Versioned Task API
- Durable queue
- Agent registry
- Runtime adapters
- Reliable task handoffs
- Controlled reactivation of Ava's dispatch
- Agent communication
- Permissions
- Audit
- Human approvals

The deliberate constraint here is that the agent count is **not** expanded before the core architecture works. Expanding the roster first would multiply integration paths across an unproven execution layer.

## Priority 2 — AI Infrastructure and Distributed Computing

Use the compute that physically exists efficiently and under control.

- Local and external model infrastructure
- Model routing
- Model evaluation
- Fallback strategies
- Amalia as a possible model-routing component
- GPU worker scheduling
- Wake-on-LAN integration
- Resource management
- Energy management

## Priority 3 — Agent Ecosystem and Engineering Automation

Extend a platform that is already dependable, rather than one that is still being built.

- Expansion of the agent team
- Specialized roles
- Shared knowledge management
- Automated engineering workflows
- Data engineering
- Research and simulation
- Reviewer and Evaluator
- Kev as a possible decision-layer component

## Cross-phase requirements

These apply in every development phase and are not deferred to a later priority:

security · data protection · agent isolation · least privilege · monitoring · observability · backup and recovery · human-in-the-loop · quality control

## How the eight development areas map to the priorities

| # | Development area | Priority |
| --- | --- | --- |
| 1 | Agent orchestration | Priority 1 |
| 2 | Agent ecosystem expansion | Priority 3 |
| 3 | Local and external AI infrastructure | Priority 2 |
| 4 | Distributed computing and GPU scheduling | Priority 2 |
| 5 | Knowledge and project management | Priority 3 |
| 6 | Engineering and research workflows | Priority 3 |
| 7 | Infrastructure, observability and automation | Cross-phase |
| 8 | Security, isolation and governance | Cross-phase |

## The eight development areas

### 1. Agent orchestration

**Basis:** Ava's planned coordination role, historical Hermes handoffs, the ACC registry and audited Plane actions. **Target:** a versioned Task API, durable queue, idempotent submission, runtime adapters, agent messages and result reconciliation. Keep backlog items separate from leased execution, and capture approval and review outcomes separately from run state. The earlier ACC plan sequences contracts and queue/recovery evidence before a cross-runtime adapter rollout; that is a scoped design sequence, not a platform release commitment. **Priority 1.** Detailed ordering within the area: not yet prioritized.

### 2. Agent ecosystem expansion

**Basis:** four existing agents, eleven published planned roles, two open system components and separate role templates. **Target:** add specialists only from an approved roster, specify ownership and shared interfaces, and record capabilities and framework decisions in the registry. The planning table's framework column records a planning state, not a binding implementation decision, and the two proposed consolidations remain undecided. See [planned roles](agents/planned-agents/README.md). **Priority 3.** Detailed ordering within the area: not yet prioritized.

### 3. Local and external AI infrastructure

**Basis:** Ollama, LiteLLM, historical Ava routing and a Prometheus scrape. **Target:** compare approved local and external model routes against repeatable quality, recovery, resource and cost criteria; validate fallback paths and provider/data constraints explicitly. Plan resource budgets around model class and workload rather than requiring every runtime to select the same backend. Amalia is recorded as a candidate routing component with its final role undetermined. **Priority 2.** Detailed ordering within the area: not yet prioritized.

### 4. Distributed computing and GPU scheduling

**Basis:** the Windows GPU worker, ComfyUI, remote access and a separately verified S3 wake primitive. **Target:** make GPU capacity available on demand with scheduling that respects jobs, power and availability; correlate wake, host readiness and actual workload health. Validate the existing wake/recovery boundary before relying on it in unattended scheduling. **Priority 2.** Detailed ordering within the area: not yet prioritized.

### 5. Knowledge and project management

**Basis:** Plane backlog, the shared knowledge vault, Git history and real handoff artifacts. **Target:** make assignments, decisions, acceptance evidence and configuration changes traceable without duplicating systems of record. Knowledge-validation cleanup is an existing backlog item. **Priority 3.** Detailed ordering within the area: not yet prioritized.

### 6. Engineering and research workflows

**Basis:** Kim's data pipeline, regression and signal diagnostics, Quinn's replay fixtures and reproducibility tests, and the scoped data release. **Target:** automate validation across approved data inputs, simulation and software releases. Historical replay must first satisfy its existing release and readiness gates; passing fixtures is not that acceptance. **Priority 3.** Detailed ordering within the area: not yet prioritized.

### 7. Infrastructure, observability and automation

**Basis:** Ansible, Docker Compose, Prometheus, Grafana, Alertmanager, Home Assistant and real Pi recovery. **Target:** improve routine recovery validation and correlate service health with workload and platform alerts. Preserve declarative deploys, scoped changes, backup verification and second-run convergence as operating checks. **Cross-phase requirement.** Detailed ordering: not yet prioritized.

### 8. Security, isolation and governance

**Basis:** named responsibilities, controlled actions, data-owner release, worker-level isolation, encrypted secrets and human approvals. **Target:** a common policy decision point, scoped credentials, audit and repeatable negative tests across runtime adapters and actions. Validate stronger isolation separately from existing worker checks. Keep release approval, model-provider eligibility and operator approval distinct. **Cross-phase requirement.** Detailed ordering: not yet prioritized.

## Target architecture — TO-BE

**Planning only.** This is a functional design, not a deployment topology or a framework selection.

```mermaid
flowchart TB
    H["Human supervisor"]
    B["Plane backlog"]
    A["Ava · planned orchestration role"]
    U["Agent Control Center"]
    KB["Shared knowledge vault"]
    subgraph CTRL["Planned execution control"]
        T["Task API"]
        P["Policy engine · access and approval"]
        Q["Durable task queue · leases and recovery"]
        R["Agent registry · capabilities"]
        AD["Runtime adapters"]
        C["Agent communication · results and handoffs"]
    end
    subgraph RES["Planned resource coordination"]
        MR["Model routing · controlled fallback"]
        SC["Resource scheduling"]
        LOC["Local inference"]
        EXT["External inference"]
        GPU["On-demand GPU capacity"]
        INF["Shared infrastructure"]
    end
    subgraph ASSURE["Planned assurance"]
        EV["Evaluation"]
        AUD["Audit and monitoring"]
    end
    AG["Existing and additional specialist agents"]
    H -->|define work| B --> A -->|request task| T
    H -->|review evidence| U
    H -->|human approval| P
    U -->|supervised request| T
    T --> P -->|authorized work| Q --> AD
    R -->|eligible capabilities| AD
    AD --> AG -->|results| C
    C --> KB
    C --> EV --> U
    C -->|reconcile result| T
    P -->|record decision| AUD
    Q -->|execution events| AUD --> U
    AG --> MR
    P -->|provider and data rules| MR
    MR --> LOC
    MR --> EXT
    AD -->|resource demand| SC
    SC --> GPU
    SC --> INF
    GPU --> LOC
    MR -->|routing telemetry| AUD
    SC -->|capacity telemetry| AUD
```
