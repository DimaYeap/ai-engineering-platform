# Target architecture (proposed)

1. Backlog records human intent. The ACC task API should record an execution request with an idempotency key and correlation identifier.
2. A durable queue should lease a job to an eligible adapter. State transitions should distinguish requested, accepted, started, completed, reviewed and reconciled. A lease is not proof of completion.
3. Policy must run before side effects. Operations requiring an approval should fail closed when no matching approval is available. The runtime cannot grant its own exceptions.
4. Runtime adapters should expose a minimal capability and result contract; the model gateway is separate from task routing. Start with one execution adapter before comparing alternatives.
5. Keep telemetry and evaluation read paths separate from action credentials. Correlate results to a destination readback without publishing input payloads. Treat a work-plane pilot, event bus and signed approval ledger as decisions, not deployment claims.

[Roadmap](../ROADMAP.md) · [Architecture diagrams](../diagrams/architecture.md)
