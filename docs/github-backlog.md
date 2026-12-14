# Proposed GitHub backlog

These are issue drafts; no remote issues or milestones exist for this snapshot.

| Milestone | Issue | Acceptance criteria |
|---|---|---|
| M1 — Core contracts | Specify task and event schemas | Versioned examples validate; invalid transitions and duplicate request keys have explicit outcomes. |
| M1 — Core contracts | Test a durable queue with a synthetic worker | Duplicate request does not create duplicate work; a worker interruption can be reconciled. |
| M1 — Core contracts | Define snapshot freshness | Missing, stale, future and timely samples remain distinguishable in a replayed dashboard fixture. |
| M2 — Scoped execution | Implement one runtime adapter | Status and result paths pass contract tests; unsupported actions fail explicitly. |
| M2 — Scoped execution | Add approval and audit checks | Missing and stale approvals cannot cause effects; permitted results correlate with destination evidence. |
| M2 — Scoped execution | Validate worker isolation | A worker reads approved fixtures but cannot mutate them or access unrelated fixtures. |
| M3 — Evidence-based expansion | Establish a routing and recovery benchmark | Fixed inputs, repeatable commands and explicit comparison criteria precede any framework adoption. |
| M3 — Evidence-based expansion | Define an inference fallback evaluation | Approved test inputs and endpoints only; distinguish routing correctness from availability and cost. |
