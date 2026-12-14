# Engineering case studies

## Observability without false precision

**Problem and baseline.** A central dashboard can mistake missing telemetry for zero usage or interpret a stopped collector as a powered-off host. Device availability and agent activity are separate questions.

**Approach and implementation.** The infrastructure role used a central collector, read-only adapters, a snapshot endpoint and a bounded state stream to supply a common read model. I owned the scope and the decision about which control functions were separate from observation. The frontend and 3D view use the same state model rather than inventing additional activity signals.

**Validation and result.** The current state endpoint returned live data containing both current and unavailable sources. Historical component acceptance tested expiry behavior when collection was interrupted. The included offline example demonstrates the freshness distinction only. Continuous coverage and long-run availability were not tested here.

## Backlog writes with external readback

**Problem and baseline.** A control application can accept a request without actually creating a correctly assigned work item. Provider priority enums also differ from the dashboard vocabulary.

**Approach and implementation.** The infrastructure role mapped the default priority explicitly, added a regression check and used a dedicated control integration. A recorded assignment was distinct from proof of execution. I owned the boundaries for live acceptance and administrative actions.

**Validation and result.** A historical live acceptance read back the item and assignment from the backlog, and confirmed cleanup. This demonstrated delivery to the backlog, not live agent dispatch or least privilege across the external service. No writes were replayed during portfolio review.

## Reproducible research handoff without exposing source data

**Problem and baseline.** A data producer and a replay consumer need consistent input. Agreement between roles does not enforce a read-only boundary.

**Approach and implementation.** A dedicated worker path used a verified read-only snapshot. The producer maintained provenance; the consumer ran replay and regression checks. I set the scope and operational approval boundary; data release remains a separate decision.

**Validation and result.** Historical acceptance recorded checksum comparisons and denied mutations against fixtures. That evidence does not establish current authorization or general agent-runtime isolation. No research inputs, rules, performance claims or code are included.
