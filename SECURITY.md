# Security and privacy

[Portfolio overview](README.md) · [Status](PROJECT_STATUS.md) · [Read-only data release](engineering/case-studies/controlled-data-release.md)

## Control model

- Infrastructure configuration goes through Git and Ansible. SOPS and age protect versioned secrets; the portfolio contains neither encrypted inventories nor decryption material.
- Human supervision governs disruptive actions and protected resources. Agent scope, service permissions, data-owner release and current runtime access are different boundaries.
- Atlas manages shared infrastructure and observes specialist runtime status; visibility does not grant authority to orchestrate or modify specialists' work.
- The scoped read-only acceptance concerns a dedicated unprivileged worker identity and one export snapshot, not all agent processes. The historical data approval does not transfer to a different export, principal or use.
- Energy telemetry is not relay authority. Critical infrastructure has a no-switch-off rule and a reactive safeguard, not a physical interlock.

## Properties that are **not** established

Stating these explicitly is part of the security model rather than an omission:

- Platform-wide agent isolation. The verified isolation is worker-level; the agent runtimes themselves share the supervising user's account.
- Persistence of the read-only export across reboot, which was never exercised.
- A common policy decision point or repeatable negative tests across runtime adapters and protected actions.
- End-to-end notification delivery and routine restore drills on the current reference date, as distinct from the historical acceptance that did verify them.

## Disclosure boundaries

This repository contains, by deliberate decision and after individual review:

- Redacted extracts of real application source, including the ACC state model, read API, telemetry adapters and the 3D office scene.
- Redacted extracts of real infrastructure configuration: Ansible roles and playbooks, Compose templates, the Prometheus scrape configuration and Grafana dashboard definitions.
- Genuine screenshots of the running system, reviewed for visible content and stripped of metadata.

It contains no production credentials, tokens or key material, no encrypted secrets or their recipients, no inventories or host variables, no confidential raw data, and no outlet-to-equipment mapping. Addresses, MAC addresses, account names, private paths and entity identifiers are replaced by placeholders throughout; the published extracts therefore cannot be applied against the real installation. Every further excerpt, screenshot or code release needs the same review for rights, provenance and indirect identification, including visible UI, metadata and embedded identifiers. The published documentation must not include address maps, account names, attendance details, credential material, source datasets or switching topology. The internal evidence register stays outside the publication tree. Do not use production input to demonstrate the portfolio without explicit approval.

No open-source license is granted by this repository. License selection is an explicit owner decision and has not been made.
