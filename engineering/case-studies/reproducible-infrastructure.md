# Reproducible infrastructure

[Portfolio overview](../../README.md#engineering-case-studies) · [Platform status](../../PROJECT_STATUS.md)

## Problem

The Raspberry Pi hosts services that the rest of the platform depends on. A service that starts today is not necessarily one I can rebuild, and a deployment that always rewrites configuration is a poor tool for routine maintenance.

## Engineering Decision

I chose Git and Ansible as the source of desired state and Docker Compose as the container lifecycle tool. We keep Mosquitto, Zigbee2MQTT and Home Assistant outside Runtipi; Runtipi is for independent convenience apps. SOPS and age let us version encrypted configuration without putting decryption material in Git.

## Implementation

Ansible roles render service configuration and Compose definitions. The operational pattern is backup before managed changes, deploy only the affected scope, check the service, and repeat the play. A targeted recovery play can resume an existing service without reconciling its entire stack.

## Agent Contributions

Atlas implemented and maintained the service roles and targeted deployment and recovery playbooks. Atlas also recorded service checks and real repeat-run outcomes, rather than treating check mode as acceptance.

## My Role

I set the architecture and change-control requirements: one managed deployment path for core services, backups before changes, and idempotence as an acceptance criterion.

## Validation and Results

The Zigbee2MQTT recovery and Raspberry Pi GPU wake-sender playbooks each recorded `changed=0` on a repeat execution. That result applies to those plays at their verified configuration, not to every role in the repository.

## Lessons Learned

Health and convergence are separate checks. One tells me the service works after the change; the other tells me a reapplication will leave the demonstrated state alone.
