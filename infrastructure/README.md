# Infrastructure

[Portfolio overview](../README.md) · [As-built architecture](../architecture/current-architecture.md) · [Platform status](../PROJECT_STATUS.md)

This section holds reviewed extracts from the private Ansible repository that deploys and recovers the platform. Everything here ran against the real installation; nothing was written for demonstration purposes.

## How to read these extracts

- **They are excerpts, not a deployable platform.** Inventories, host variables, service bindings, connection settings and encrypted secrets stay private, so the files cannot be applied as they stand.
- **Angle-bracket values are redactions, not defaults.** A value such as `<BOOT_PARTUUID>` replaces a real identifier that must not be published. The surrounding logic is unchanged.
- **Identifiers that are deliberately absent:** device serials, partition and dongle IDs, MAC addresses, LAN and overlay-network addresses, notification destinations, account names, private filesystem paths and any mapping between a power outlet and the equipment it feeds.
- **Upstream components keep their own licensing.** Mosquitto, Zigbee2MQTT, Home Assistant, Prometheus, Grafana and Ansible itself are integrated, not authored here. The engineering contribution is in the roles, recovery procedures, safety assertions and telemetry integration.

## Node responsibilities

| Node | Role in the platform |
| --- | --- |
| AI hub — BOSGAME M5 | Agent runtimes, local inference, model gateway, ACC and the shared knowledge vault |
| Monitoring server — ThinkPad T430 | Prometheus, Grafana, Alertmanager, Plane and the dual-display kiosk |
| IoT node — Raspberry Pi 4 | Home Assistant, Zigbee2MQTT, Mosquitto, energy telemetry and the GPU wake sender |
| GPU worker — Windows | On-demand GPU compute, reached over a verified S3 wake path |

## Contents

| Area | What it contains |
| --- | --- |
| [Ansible](ansible/README.md) | The IoT stack playbook, SOPS secret handling and the idempotence fixes behind second-run convergence |
| [Docker Compose](docker/README.md) | Per-service Compose templates, meaningful health checks and explicit hardware passthrough |
| [IoT node](iot-node/README.md) | Broker least privilege, the Z-Stack coordinator recovery check and the Home Assistant configuration |
| [GPU worker](gpu-worker/README.md) | The on-demand wake sender and the scope of the verified S3 wake path |
| [Backup and recovery](backup-recovery/README.md) | The scheduled stack backup role, the fail-closed Pi boot-disk recovery playbook and the Zigbee network resume playbook |

Monitoring lives in [observability](../observability/README.md), beside the dashboards it deploys.

Further areas are added as their source material passes provenance, rights and privacy review. An area is only present here once it has real, reviewed content behind it.

## Material that is deliberately not published

| Material | Reason |
| --- | --- |
| The outlet-safety role, including its safeguard template | Built entirely from the mapping between power outlets and the equipment they feed. Described in prose only. |
| The energy and GPU-worker kiosk dashboards | Each pairs a named machine with its specific outlet, and the energy dashboard additionally uses occupancy and room climate entities. |
| Alert routing and notification templates | Contain notification destinations. |
| Inventories, host variables, connection settings, encrypted secrets and recipients | Deployment detail that would make the extracts actionable against the real installation. |

## Operating principles these extracts encode

**Verify before you change.** The recovery playbooks assert disk identity, mount state and backup completeness before any write, and refuse to continue when an assertion fails rather than proceeding on a best guess.

**Back up before you touch.** Both recovery paths create a protected copy first, verify it byte for byte or by archive listing, and only then allow a repair or restore step to run.

**Converge, do not recreate.** The Zigbee recovery resumes the existing deployment and its existing network. It never re-pairs devices or regenerates network parameters, because that would silently destroy a working radio network.

**Second-run convergence is the acceptance criterion.** A role is accepted when a repeat run reports no changes. That is a statement about the specific play that was run, not a claim about the whole estate.
