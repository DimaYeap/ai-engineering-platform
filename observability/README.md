# Observability

[Portfolio overview](../README.md) · [Distributed observability case study](../engineering/case-studies/distributed-observability.md) · [Infrastructure](../infrastructure/README.md)

Monitoring runs on the ThinkPad T430 rather than on the AI hub, so that metrics, alerts and the backlog stay available when the hub is busy, rebooting or being reconfigured. On the documented operating check, five of five Prometheus targets were up.

| File | Purpose |
| --- | --- |
| [`prometheus.yml.j2`](prometheus.yml.j2) | The deployed scrape configuration, with target addresses parameterised |
| [`grafana-dashboards/`](grafana-dashboards/) | Three reviewed kiosk dashboards, one per Linux node |

## What is scraped

Five jobs: host metrics from each of the three Linux nodes, Home Assistant's metrics endpoint, and the LiteLLM gateway. Host and application metrics therefore arrive through the same pipeline, which is what makes it possible to put a service's health and the machine's load on one screen.

The Home Assistant job authenticates with a bearer token read from a root-owned file on the monitoring host via `credentials_file`. The token is never a template variable, never in the repository and never in a rendered config that Ansible diffs, because a templated secret ends up in logs and change output.

## Dashboards and what was removed before publication

The three published dashboards are the real kiosk definitions for the AI hub, the IoT node and the monitoring server. They use ordinary `node_exporter` series: CPU as `100 * (1 - avg(rate(node_cpu_seconds_total{mode="idle"}[5m])))`, memory from `MemAvailable/MemTotal`, root filesystem usage, thermal zones, and on the AI hub the AMD DRM series for GPU utilisation, VRAM and GTT.

**Energy panels were deliberately removed from each of them.** Every host dashboard also carried a power and energy panel for the outlet that feeds that machine, and the two purely energy-focused dashboards were built almost entirely from such panels together with room climate and occupancy entities. Publishing either would disclose which outlet supplies which equipment, and room-occupancy entities would disclose presence information. Both classes are excluded by the project's own privacy rules wherever they appear, including inside the published configuration excerpt, so:

- The AI hub, IoT node and monitoring-server dashboards are published with their outlet panels stripped.
- The complete energy dashboard and the GPU-worker dashboard are **not** published. Selected static crops appear in the [energy case study](../engineering/case-studies/energy-monitoring-and-protection.md#live-grafana-captures). Genericising their panel titles would not help, because each pairs a named machine with its specific outlet, and the mapping could be reconstructed by combining the two.

The datasource UID is parameterised as `${DS_PROMETHEUS}` rather than carrying the deployment's own identifier.

## Energy telemetry, described rather than exported

ESPHome meters report power and energy into Home Assistant, which exports a deliberately short allowlist of entities to Prometheus. The allowlist is the design decision worth noting: metric export is opt-in per entity, not opt-out, so a newly added sensor is invisible to the monitoring stack until someone adds it explicitly. One high-churn sensor class is additionally excluded from the recorder, because it produced roughly 100,000 state changes a day and no long-term statistics.

The protective rule that infrastructure outlets are never switched off, and the Home Assistant safeguard that reacts if one does go off, are implemented in a role that is **not** published in any form. That role is built entirely from the outlet-to-equipment mapping. It is described in the [energy case study](../engineering/case-studies/energy-monitoring-and-protection.md) in prose only.

**Boundary:** the safeguard is reactive. It notices and responds; it is not a physical interlock, and a live relay actuation was not exercised for this documentation.

## Alerting

Alertmanager runs beside Prometheus and routes to a self-hosted notification service and to Home Assistant. Scoped delivery through both paths was verified historically. Alertmanager was responsive on the reference date, but no notification was replayed, so current end-to-end delivery is not claimed. Alert rule and routing templates are not published, because the routing config contains notification destinations.
