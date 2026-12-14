# Roadmap

## M1 — Core contracts and local reproducibility

- Version task, snapshot and lifecycle events. Agree on idempotency ownership and how to represent unknown state.
- Demonstrate a durable queue with retry and lease recovery against a synthetic worker. Keep the existing backlog distinct from execution state.
- Prove one path from request to result and destination readback, including duplicate delivery and worker interruption.

## M2 — Scoped execution, policy and isolation

- Add one minimal existing-runtime adapter with capability discovery and explicit unsupported operations.
- Require approval and server-side authorization where applicable. Test refusal, replay, stale approval and how denial is audited.
- Document which principals can read, write or run each scoped action. Validate isolation with harmless fixtures before making stronger claims.

## M3 — Evaluation and selective expansion

- Build a fixed evaluation set for routing, failure recovery and reviewer behavior. Compare additional tooling only against the established baseline.
- Compare supervised local and external routing on correctness, reliability and operational cost. Establish data and spend limits before external tests.
- Add additional roles, frameworks or infrastructure only if measurements show a specific advantage. No date or performance commitment is implied.

[Proposed GitHub issues](docs/github-backlog.md)
