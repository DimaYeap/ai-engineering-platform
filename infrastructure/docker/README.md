# Docker Compose

[Infrastructure](../README.md) · [Reproducible infrastructure case study](../../engineering/case-studies/reproducible-infrastructure.md)

Each core service is its own Compose project, rendered from an Ansible template. Images are pinned to explicit versions rather than tracking `latest`.

| File | Service |
| --- | --- |
| [`mosquitto-compose.yml.j2`](mosquitto-compose.yml.j2) | MQTT broker |
| [`zigbee2mqtt-compose.yml.j2`](zigbee2mqtt-compose.yml.j2) | Zigbee coordinator bridge |
| [`homeassistant-compose.yml.j2`](homeassistant-compose.yml.j2) | Home automation |

## Health checks that prove something

The Mosquitto health check publishes a real message at QoS 1 and waits for the broker's `PUBACK`. That one round trip proves the broker is up, that authentication succeeded and that the ACL permits the topic. A TCP connect or a process check would have proven only the first of the three.

The topic deliberately sits under a prefix the ACL allows. Using `$SYS` instead would be denied and the check would fail with exit 27 on a perfectly healthy broker. The message is not retained, so it has no effect on Home Assistant's discovery.

Zigbee2MQTT gets a 180-second `start_period` because Z-Stack commissioning was measured at roughly 67 seconds before its frontend starts listening. A shorter grace period marks a healthy container unhealthy during every start.

## Hardware and privilege

The Zigbee coordinator is bound through its stable `/dev/serial/by-id/...` path, never `/dev/ttyUSB0`, because that number can change on boot or when a device is re-plugged — which is exactly how a radio bridge silently attaches to the wrong device.

No container runs privileged. Hardware is passed explicitly to the single service that owns it: the coordinator belongs to Zigbee2MQTT alone, and Home Assistant never receives it. Home Assistant does use host networking, which it needs for mDNS and SSDP discovery.

## Deliberate absence of `depends_on`

Zigbee2MQTT does not declare a dependency on Mosquitto, because they are separate Compose projects and `depends_on` cannot cross that boundary. Instead Zigbee2MQTT retries its own MQTT connection, and the deploying role waits for a healthy broker before starting it. Ordering lives where it can actually be enforced.

All containers cap their JSON log files, which on an SD-card or USB-SSD host is a durability measure rather than a cosmetic one.
