# IoT node — Raspberry Pi 4

[Infrastructure](../README.md) · [Reproducible infrastructure](../../engineering/case-studies/reproducible-infrastructure.md) · [Raspberry Pi recovery](../../engineering/case-studies/raspberry-pi-recovery.md)

The Pi boots from a USB SSD rather than an SD card and runs the services that need to be physically close to the devices: the MQTT broker, the Zigbee bridge, Home Assistant and the GPU wake sender. Keeping the radio and MQTT path on this node means home automation keeps working when the AI hub is unavailable.

| Extract | Contents |
| --- | --- |
| [`mosquitto-role/`](mosquitto-role/) | Broker deployment, ACL, and the idempotent password-file handling |
| [`zigbee2mqtt-role/`](zigbee2mqtt-role/) | Coordinator defaults and the Z-Stack coordinator check |
| [`homeassistant-role/`](homeassistant-role/) | The configuration template, with entity identifiers redacted |

## Least privilege on the message bus

Mosquitto runs with `allow_anonymous false` and an ACL that has no global section at all. Anything not listed is denied. Two service users exist, each permitted exactly two topic prefixes. Credentials come from SOPS and appear in the role only as variable references.

## Recovering a stuck Zigbee coordinator

[`coordinator_check.py`](zigbee2mqtt-role/coordinator_check.py) is the most specific piece of engineering on this node. It speaks the Z-Stack serial protocol directly, builds a `SYS_PING`-style frame with its own XOR checksum, and reads the coordinator's device state.

It exists because of a concrete failure mode. When Zigbee2MQTT aborts commissioning on a timeout, the chip stays in `COORD_STARTING`. Every later start then fails with a message claiming that a network with the same PAN ID already exists nearby — which is misleading, because no foreign network is involved. The fix is a firmware soft reset, and the script sends one **only** in that state.

Everything about it is deliberately conservative. It never erases NVRAM, never changes the network key and never discards pairings, because any of those would force re-pairing every device by hand. If Zigbee2MQTT already holds the serial port, the script treats that as a normal condition and exits successfully rather than fighting for the device. An unexpected state produces no action at all.

## Home Assistant configuration

The published template shows two decisions and redacts the identifiers behind them.

Metric export to Prometheus is an **allowlist**, entity by entity. A new sensor is invisible to monitoring until it is added deliberately, which is the opposite of the usual default and the reason no radar coordinate has ever reached the metrics pipeline.

The recorder excludes exactly one high-churn sensor class and nothing else. It produced about 100,000 state changes a day with no long-term statistics, while every other reading the integration reports is still recorded. The exclusion is narrow on purpose: it solves a write-amplification problem on a USB SSD without making the system forget things that matter.

Ansible creates `automations.yaml`, `scripts.yaml` and `scenes.yaml` with `force: false` and never touches them again, because Home Assistant owns them at runtime. The main `configuration.yaml` is templated and does include a `packages/` directory, so hand-written additions have somewhere to live that Ansible will not overwrite.

Real entity identifiers are replaced by placeholders and the allowlist is shortened. Those names encode which outlet feeds which machine, which room a sensor sits in, and which rooms are monitored for occupancy. None of that may be published, so the excerpt shows the mechanism and withholds the inventory.
