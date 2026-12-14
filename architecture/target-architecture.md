# Target architecture — TO-BE

[Portfolio overview](../README.md) · [Roadmap](../ROADMAP.md) · [Current architecture](current-architecture.md)

**Planning only.** Boxes are intended responsibilities and contracts, not deployed services or framework selections. Existing products appear where the design would reuse their role.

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

Ava proposes work based on the backlog; the Task API hands authorized work to a durable execution queue. The registry describes eligibility, while adapters define what each runtime can actually do. Results, retries and review remain distinguishable in the audit trail. The policy decision gates protected work and provider selection, with a human approval path. Model selection and capacity scheduling are separate decisions: a model route does not authorize waking hardware, and available hardware does not authorize sending data to an external provider.
