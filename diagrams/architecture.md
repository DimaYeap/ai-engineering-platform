# Architecture diagrams

**Legend:** solid blue boxes are implemented for the stated scope; dashed amber boxes are planned or incomplete; dashed gray boxes identify paused or conditional paths. Historical writes are labeled. Arrows are logical flows, not a network map.

## 1. AS-IS: observation and a separate control path

```mermaid
flowchart LR
    H[Linux and monitoring signals] --> C[Collector]
    O[Local model inventory] --> C
    C --> B[ACC state API]
    R[Configured registry] --> B
    B --> V[Dashboard and read-only 3D view]
    W[Dedicated backlog connector] -->|Historic live write and readback| P[Backlog]
    classDef built fill:#dbeafe,stroke:#1d4ed8,color:#172554
    class H,C,O,B,R,V,W,P built
```

## 2. TO-BE: framework-neutral execution

```mermaid
flowchart LR
    P[Existing backlog] --> T[Versioned task API]
    T --> Q[Durable queue and reconciliation]
    Q --> G[Policy and approval gate]
    G --> R[Capability router]
    R --> A[Runtime adapters]
    A --> E[Evidence and evaluation]
    E --> D[Existing ACC read model]
    classDef built fill:#dbeafe,stroke:#1d4ed8,color:#172554
    classDef plan fill:#fef3c7,stroke:#92400e,color:#451a03,stroke-dasharray: 5 4
    class P,D built
    class T,Q,G,R,A,E plan
```

## 3. Agent communication

```mermaid
flowchart LR
    U[Human operator] --> P[Backlog]
    T[Agent activity signals] --> A[ACC observations]
    V[Historical dispatch role] -.-> H[Historical task and review handoff]
    H -.-> K[Specialist runtime profiles]
    classDef built fill:#dbeafe,stroke:#1d4ed8,color:#172554
    classDef paused fill:#f1f5f9,stroke:#475569,color:#1e293b,stroke-dasharray: 3 3
    class U,P,T,A,K built
    class V,H paused
```

## 4. Task ownership and orchestration

```mermaid
flowchart TD
    I[Operator intent] --> L[Existing backlog and task records]
    L -.-> S[Proposed execution request]
    S --> C[Validate job and eligible capabilities]
    C --> F{Approval required}
    F -->|Yes| P[Wait for operator approval]
    F -->|No| R[Lease to selected worker]
    P -->|Matching approval| R
    R --> E[Reconcile result and review]
    classDef built fill:#dbeafe,stroke:#1d4ed8,color:#172554
    classDef plan fill:#fef3c7,stroke:#92400e,color:#451a03,stroke-dasharray: 5 4
    class I,L built
    class S,C,F,P,R,E plan
```

## 5. Local and external inference

```mermaid
flowchart LR
    A[Agent runtime] -.->|Request path not exercised| B[Model gateway]
    B -.->|Candidate route| L[Local inference service]
    B -.->|Conditional route| X[External providers]
    L -->|Inventory observed| O[ACC read model]
    classDef built fill:#dbeafe,stroke:#1d4ed8,color:#172554
    classDef conditional fill:#f1f5f9,stroke:#475569,color:#1e293b,stroke-dasharray: 3 3
    class A,B,L,O built
    class X conditional
```

## 6. Security and permissions

```mermaid
flowchart LR
    S[Telemetry sources] -->|Observation| M[ACC read model]
    O[Operator] -->|Selected paths historically tested| C[Server-side authorization]
    C --> E[Scoped operation and audit]
    O -.-> A[Proposed uniform approval policy]
    A -.-> W[Proposed scoped worker identities]
    classDef built fill:#dbeafe,stroke:#1d4ed8,color:#172554
    classDef plan fill:#fef3c7,stroke:#92400e,color:#451a03,stroke-dasharray: 5 4
    class S,M,O,C,E built
    class A,W plan
```

The observed control path is deliberately narrower than a platform-wide approval service. The diagram does not imply full agent-runtime isolation.
