# Validation

| Evidence class | Checks | Scope and limitations |
|---|---|---|
| Current read-only probes | ACC health, live state, registry and capabilities; model inventory, gateway liveness, monitoring readiness; selected service and profile metadata | No task submission, model generation, restart, physical control or private-data access test |
| Historical private acceptance | Backlog creation and destination assignment readback; selected guarded service actions and denial; component regressions; separate worker fixture acceptance | Historical outcomes only; not a replay of the current deployment and not a platform security guarantee |
| Public examples | `python3 -B -m unittest discover -s tests -v`; module commands in [Public demonstrations](demo.md) | Twelve tests cover synthetic freshness and deterministic role handoff, including rejection, missing approval and validation failure |
| Public dashboard | Offline Chromium at desktop and mobile widths; no non-document requests, console errors or horizontal overflow in those viewports | Static synthetic reconstruction; neither production UI code nor real telemetry |

The freshness example returns `available` for a timely sample, `stale` for an old sample, and `unknown` for missing or future samples. It deliberately does not infer a device or agent state. The workflow simulates roles and decisions rather than invoking LLMs or an authentication service. GitHub Actions configuration is prepared; no hosted CI run occurred during local review.
