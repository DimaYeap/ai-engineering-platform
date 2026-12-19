# Energy monitoring and protection

[Portfolio overview](../../README.md#engineering-case-studies) · [Platform status](../../PROJECT_STATUS.md)

## Problem

The devices that report power also expose relays. A generic power-saving rule can interrupt an infrastructure service or an active device.

## Engineering Decision

I separated measurement from switching authority. Infrastructure outlets are subject to a no-switch-off rule. An explicitly controlled, non-infrastructure load has a separate approval and power check.

## Implementation

ESPHome outlets send instantaneous power and cumulative energy to Home Assistant. Prometheus collects the allowed measurements; Grafana displays them. A plug-in power meter also tracks the 3D printer’s electrical power draw. This measures power at the outlet, not print progress. An Ansible-managed Home Assistant safeguard observes an off event on a protected outlet, attempts to restore power and notifies the operator. Switching the separately controlled outlet requires explicit human approval and an immediately preceding reading under **5 W**.

## Agent Contributions

Atlas integrated the Home Assistant energy metrics and encoded the protected-outlet safeguard in the managed configuration.

## My Role

I set the hard switching boundaries and retain authority over any action that requires explicit approval. A watt reading is an input to the decision, not an authorization.

## Validation and Results

Energy data feeds the shared dashboards. The protection behavior is documented in the deployed configuration; no protected outlet was deliberately switched to test this portfolio. A reactive restore is not a physical interlock or a guarantee of uninterrupted power.

## Live Grafana captures

The panels below were captured from the running T430 monitoring stack. Only the relevant pixels are shown; the original dashboard and its data sources stay private.

**Environmental sensors.** Room temperature and relative humidity as displayed at capture time.

![Two Grafana panels showing measured room temperature and relative humidity at capture time](../../assets/screenshots/grafana-room-climate.jpg)

**Electrical power.** A three-hour view of smart-plug power measurements in watts. Device labels and outlet assignments are omitted.

![Grafana chart comparing three hours of anonymised smart-plug power readings in watts](../../assets/screenshots/grafana-power-traces.jpg)

**3D printer.** The plug-in meter's cumulative energy counter in kWh. This is electricity measured at the outlet, not print progress or energy per print.

![Grafana cumulative energy counter for the 3D-printer power meter](../../assets/screenshots/grafana-printer-energy.jpg)

## Lessons Learned

Make dangerous actions harder to express than safe observations. A status view should expose power without inferring which actions are allowed.
