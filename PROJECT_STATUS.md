# Platform status and validation

[Portfolio overview](README.md) · [Roadmap](ROADMAP.md) · [As-built architecture](architecture/current-architecture.md) · [Agent planning](agents/planned-agents/README.md)

**Reference date: December 14, 2026.** A final read-only verification pass was repeated immediately before this release candidate was assembled. The status below combines dated operating observations, implementation evidence and named historical acceptance tests. The documentation pass repeated selected read-only checks: ACC state, Prometheus target health, gateway and dispatch unit metadata, and export mount presence. It did not trigger a task, alert, inference request, restore, relay action, mount or wake. The GPU worker was not probed at all, so its absence from the scrape list says nothing about its power state. Refresh the operating column before release.

| Status | Meaning |
| --- | --- |
| **Implemented and Verified** | The implementation exists and the specific stated acceptance criterion has evidence. |
| **Implemented** | Source, configuration or deployment exists; this label alone makes no end-to-end claim. |
| **Historically Verified** | A prior dated test established the stated behavior. No claim that it still runs. |
| **Live** | Observed operating within the stated read-only scope on the reference date. |
| **In Progress** | Work is under way; acceptance is incomplete. |
| **Paused** | An existing execution path is deliberately inactive or not mounted in the observed baseline. |
| **Blocked** | A named prerequisite or evidence gate prevents the stated outcome. |
| **Planned** | Documented intent, not deployed capability. |
| **Not Verified** | No adequate evidence for the stated criterion or present operating state. |

## Deployed platform and acceptance boundaries

| Area and component | Implementation | Operation on reference date | Validation and remaining boundary |
| --- | --- | --- | --- |
| BOSGAME M5 · AI hub | Implemented and Verified | Live | Host metrics, ACC, Ollama and LiteLLM service metadata observed. |
| ThinkPad T430 · operations | Implemented and Verified | Live | Host metrics and services recorded; kiosk mapping has separate acceptance. |
| Raspberry Pi 4 · IoT and USB SSD | Implemented and Verified | Live | Healthy core services and read-write SSD root in the December report. |
| Windows GPU worker · ComfyUI and remote access | Implemented | Not Verified | Remote access Historically Verified. The node reported as unreachable with no telemetry at the final check, which establishes only that it did not respond: it does not determine whether the machine is off, asleep, awake without network, or unresponsive for another reason. ComfyUI is documented on the node; no job was run for this check. |
| Tailscale, SSH, Git and Ansible | Implemented and Verified | Live | Managed service configuration and tested deployments; not a new whole-estate access audit. |
| Docker Compose, SOPS and age | Implemented and Verified | Live | Core deployment and encrypted configuration verified by scoped deployments. Repeat `changed=0` is play-specific. |
| Pi USB-SSD recovery and IoT resume | Implemented and Verified | Live | Historically Verified recovery of existing boot and IoT state; not a fresh restore of every backup. |
| Backup jobs and recovery drills | Implemented | Live: Pi backup timer in report | Verified incident image and Zigbee archive; recurring end-to-end restores Not Verified. |
| Home Assistant, Zigbee2MQTT, Mosquitto and Runtipi | Implemented and Verified for core IoT | Live: core IoT | Core containers healthy; Runtipi is separate. Convenience-app health not included in that check. |
| ESPHome energy telemetry and relay safeguards | Implemented | Live: telemetry | Measurements available; safeguard is reactive. A live relay actuation was not exercised. |
| Prometheus and Grafana | Implemented and Verified | Live | Five of five targets up at the final read-only check — host metrics for all three Linux nodes plus Home Assistant and the LiteLLM gateway. Grafana answered its health endpoint. |
| Alertmanager and notification integrations | Implemented and Verified | Live: Alertmanager | Historically Verified scoped delivery, including Home Assistant and ntfy paths; not replayed on the reference date. |
| ThinkPad kiosk | Implemented and Verified | Live in status report | Two displays, Grafana and ACC office; restored output mapping accepted. |
| Plane · backlog | Implemented and Verified | Live | Readable in status report. Earlier ACC creation and assigned-item readback are separate evidence. |
| Shared Obsidian vault and Git · knowledge and history | Implemented | Shared working records | Handoffs, runbooks and commits available. Knowledge-validation cleanup remains in the backlog. |
| Hermes Agent · Atlas, Kim, Quinn | Implemented and Verified for profiles | Live: profiles observed | Registry and activity readback; profile availability does not imply a running task. |
| OpenClaw · Ava, planning and reviews | Implemented | Paused: automatic dispatch | The OpenClaw gateway unit and both delegation-bridge timers were confirmed **disabled** at the final read-only check. A separate read-only timer that mirrors Ava's persona into a versioned repository is active; it is bookkeeping, not dispatch, and does not route work. A separate Hermes gateway does not prove a replacement Ava workflow. |
| Ava → Kim / Quinn local handoff bridge | Implemented | Paused | Historically Verified for scoped delegations; references, review and retry behavior documented. No current end-to-end dispatch claim. |
| ACC dashboard, collector and shared live state | Implemented and Verified | Live: backend and collector units active | Backend, collector and live state confirmed; combines host, agent, model, resource and energy information. |
| ACC Agent Registry, SSE and 3D office view | Implemented and Verified | Live: deployed ACC and office view | Configured four-agent registry; same state for both views. The documentation pass read the state endpoint, not a new SSE/browser acceptance cycle. |
| ACC Task Ledger, Plane control and audit | Implemented | Live: ACC read path | Historically Verified assigned work-item creation and audited Grafana restart. Legacy task mutations are demo-only; no fresh control action, automatic dispatch or general runner established. |
| Ollama local inference | Implemented and Verified | Live: service | Local generation and embedding classes configured. No fresh generation request or benchmark. |
| LiteLLM, PostgreSQL and external routes | Implemented and Verified | Live: gateway and scrape target | Config and historical route decisions; endpoint health does not validate every external provider, model or fallback today. |
| Historical local/remote fallback for Ava | Implemented | Paused with Ava dispatch | Historically Verified within Ava’s scoped gateway path. General routing/evaluation remains planned. |
| Wi-Fi wake sender | Implemented and Verified | Not Verified on reference date | Two S3 tests Historically Verified. Only S3 wake has been verified; no fresh power or wake check. |
| Kim’s historical data pipeline and provenance | Implemented and Verified for named artifacts | Not Verified: active job | Independently checked historical release content; no public dataset and no claim that all research windows are approved. |
| Dedicated read-only research export | Implemented and Verified | **Blocked**: mount unit loaded but inactive | Historically Verified **28/28** access checks, **112,358 of 112,358** independently verified files and **15/15** independent worker probes. The scoped data-owner approval record still binds the exact snapshot and worker and covers **18 of 139** candidate data partitions. The snapshot is not mounted, so the data cannot currently be read and no wider authorization exists. |
| Permissions, human approvals and agent isolation | Implemented: scoped controls | Live: policy and role boundaries | Worker isolation Historically Verified; full runtime isolation Not Verified. Release ownership, human approval and execution credentials are distinct. |
| Multi-symbol replay engine | Implemented and Verified | Not Verified: no launch in this check | The engine itself exists and was accepted. Implementation is distinct from the three rows below. |
| Multi-symbol fixture and regression tests | Implemented and Verified for fixtures | Historical test result | Controlled fixture runs with deterministic repeat artifacts and a passing regression suite in the readiness record. A fixture pass is not a historical run. |
| Historical multi-symbol execution | In Progress | **Blocked** | No accepted historical multi-symbol run exists in the cited readiness record. General development of the capability continues; the concrete historical execution stays Blocked while its gates are unmet. |
| Readiness and data approvals for historical replay | In Progress | **Blocked** | Research-specific readiness gates and authorized historical inputs are open. The scoped export approval does not cover them, and verifying them is a separate step from running the engine. |
| Kim’s reproducible decision diagnostics | Implemented and Verified | Historical development result | Stop-reason counts in the [diagnostic case study](engineering/case-studies/research-pipeline-diagnostics.md). Performance and out-of-sample validation Not Verified by that run. |

## Target capabilities and planning gaps

| Scope | Implementation | Operating status | Next evidence |
| --- | --- | --- | --- |
| Controlled Task API, durable queue, runtime adapters and agent messaging | Planned | Not deployed as a common execution platform | Contract, denied actions, deduplication, recovery and destination readback. |
| Agent expansion, capability registry and framework choices | Planned | Four existing agents in the runtime registry | Versioned approved roster; roles and components separated. The December 12 planning table is available: 21 entries comprising four existing agents, fifteen planned roles and two open system components, of which eleven roles and both components are published. |
| Broader model routing, fallback, evaluation and resource accounting | Planned | Scoped gateway precedent only | Reproducible routing and failure evaluation with approved data and budgets. |
| GPU resource scheduling and demand management | Planned | S3 primitive Historically Verified | Capacity and recovery behavior at a supervised scheduling boundary. |
| Platform-wide policy, audit and isolation | Planned | Scoped protections exist | Proven policy enforcement across runtimes and protected actions. |

The 21-entry figure concerns the planning table only. It is not the four-agent live registry, not the backlog’s knowledge-validation issue, and not any count of validator findings. Planned roles carry a planning-stage framework column rather than a binding implementation decision, and the two proposed role consolidations remain undecided. See [planned roles and open components](agents/planned-agents/README.md).
