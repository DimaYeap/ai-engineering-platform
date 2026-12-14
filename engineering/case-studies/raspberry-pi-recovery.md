# Raspberry Pi USB-SSD recovery

[Portfolio overview](../../README.md#engineering-case-studies) · [Platform status](../../PROJECT_STATUS.md)

## Problem

The Pi stopped booting from its USB SSD. It held an existing Zigbee network, so rebuilding from scratch would have added unnecessary risk to the incident.

## Engineering Decision

We chose to recover the existing disk and then resume the existing Zigbee2MQTT deployment as a separate step. A verified disk image preceded the repair; service validation came after boot validation.

## Implementation

Atlas checked the FAT boot filesystem offline and recovered firmware, kernel and initramfs files matching the installed system, preserving the existing boot configuration. Before resuming Zigbee2MQTT, Atlas checked the SONOFF ZBDongle-P, verified Mosquitto health and the match between network configuration and coordinator backup, and validated a separate archive of the Zigbee2MQTT data. A targeted play started the existing container with pairing closed; Home Assistant receives devices through MQTT discovery.

## Agent Contributions

Atlas diagnosed the disk, automated and recorded backup and boot-file restoration, and implemented the narrowly scoped Zigbee2MQTT recovery play.

## My Role

I set the preservation and approval boundaries: protect the existing disk and network state and avoid unnecessary reconfiguration. Physical handling and approval of boot changes remained human decisions.

## Validation and Results

The pre-repair image was checked against the source disk. The Pi booted with its SSD root mounted read-write, Zigbee2MQTT became healthy, the MQTT bridge came online, and the repeat service-recovery play reported `changed=0`. This was a real recovery of the installed system, not a clean-room restore of every backup.

## Lessons Learned

Prove storage, boot, broker and radio health separately. That keeps a successful OS boot from masking an application failure.
