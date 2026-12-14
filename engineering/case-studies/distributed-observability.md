# Distributed observability

[Portfolio overview](../../README.md#engineering-case-studies) · [Platform status](../../PROJECT_STATUS.md)

## Problem

Host health, IoT and model serving span different machines. A service-specific dashboard cannot tell me how a fault correlates with the rest of the platform.

## Engineering Decision

We centralized metric collection and visualization on the ThinkPad T430. Prometheus, Grafana and Alertmanager have separate jobs: collection and rules, visualization, and alert delivery routing.

## Implementation

Prometheus scrapes node metrics from the BOSGAME M5, ThinkPad T430 and Raspberry Pi 4, plus Home Assistant and LiteLLM. Grafana displays host and energy telemetry. Ansible configures greetd, Sway and Chromium for a two-display kiosk: Grafana on one display, the ACC office on the other. When display connector enumeration changed, Atlas corrected the output mapping and restored the office to its intended display.

## Agent Contributions

Atlas deployed the monitoring and kiosk stack, integrated the exporters and service metrics, repaired display targeting, and gathered operational and acceptance evidence.

## My Role

I set the requirement for shared observability and a physical operator view spanning infrastructure and agents.

## Validation and Results

Five of five targets reported `up` in the December 14 checks. The kiosk and its corrected mapping were accepted separately, and alert delivery has historical acceptance; the current scrape check did not trigger an alert.

## Lessons Learned

A reachable scrape target, a working renderer and an end-to-end notification answer different operational questions.
