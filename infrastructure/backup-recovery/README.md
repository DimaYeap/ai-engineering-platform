# Backup and recovery

[Infrastructure](../README.md) · [Raspberry Pi recovery case study](../../engineering/case-studies/raspberry-pi-recovery.md) · [Reproducible infrastructure case study](../../engineering/case-studies/reproducible-infrastructure.md)

Three reviewed extracts: the scheduled backup role that protects the IoT core services, and the two recovery playbooks used during the real Raspberry Pi USB-SSD boot outage.

| File | Purpose |
| --- | --- |
| [`stack-backup-role/`](stack-backup-role/) | Daily verified archive of the IoT core service directory, deployed as a hardened systemd service and timer |
| [`pi-usb-ssd-recovery.yml`](pi-usb-ssd-recovery.yml) | Fail-closed image backup, FAT inspection and boot-file restoration for the Pi's USB boot SSD |
| [`zigbee-network-recovery.yml`](zigbee-network-recovery.yml) | Resumes the existing Zigbee2MQTT deployment without recreating its network |

## The scheduled backup role

The role installs a script, a service unit and a timer. Three design details matter more than the archiving itself:

**The archive is never visible in a half-written state.** The script writes to `<archive>.partial` under an `EXIT` trap and renames it only after the integrity checks pass. A truncated archive can therefore never be mistaken for a valid one.

**Integrity is checked twice, two different ways.** `gzip -t` validates the compression stream, then a full `tar -tzf` extraction to `/dev/null` catches archive-level damage that the gzip check alone does not see.

**The listing is read once and reused.** The script captures the member list into a variable instead of piping `tar` into `grep -q`. Piping into `grep -q` closes the pipe early, `tar` dies on `SIGPIPE`, and the check then reports a missing file that is actually present. This was a real false negative, and the comment in the script records it so the pattern is not reintroduced.

The unit itself runs with `ProtectSystem=strict`, `ProtectHome=true`, `PrivateTmp=true` and `NoNewPrivileges=true`, with write access granted only to the backup directory and read-only access to the source. The timer uses `Persistent=true` so a run missed during downtime is caught up rather than skipped, plus a randomized delay so it does not collide with other timers.

A final check confirms that the Zigbee coordinator backup is inside the archive and warns loudly if it is not, because that one file is what makes the network recoverable.

## Fail-closed Pi boot-disk recovery

This playbook was written for a single real incident: the Pi's USB boot SSD lost its boot filesystem. The structure is deliberately defensive, and every destructive phase is gated by assertions that come before it.

| Phase | Gate that must pass first |
| --- | --- |
| Image backup | The attached disk carries both expected partition IDs, and both source partitions are mounted read-only |
| FAT repair | A complete `0600` image exists whose size equals the live disk, and the boot partition is **not** mounted |
| Boot-file restore | The same completeness check, the boot partition is unmounted, the root source is read-only, and the FAT passes a read-only check |

Two details are worth calling out. The image is compared with `cmp` against every byte of the source disk, so completeness is proven rather than assumed from a size match alone. And FAT repair only runs when the preceding **read-only** `fsck.vfat -n` actually reported inconsistencies, so a healthy filesystem is never written to.

The restoration rebuilds boot files from the packages already installed on the Pi's own root filesystem rather than from an internet download, then compares the restored firmware, kernel and initramfs against those package files with `cmp`. `config.txt` and `cmdline.txt` are recreated only when absent, with `force: false`, so an existing configuration is never overwritten. The temporary mount is flushed, unmounted and removed in an `always` block, and a closing read-only `fsck.vfat -n` confirms the filesystem is still consistent after the writes.

**Scope boundary:** this recovered an existing installation from a verified image of itself. It is not a full restoration onto a spare disk, and no such restore has been exercised.

## Zigbee network resume

A Zigbee network's identity lives in its coordinator and its configuration. Recreating it means re-pairing every device by hand, so the playbook's whole purpose is to resume rather than rebuild.

Before it starts anything, it confirms the exact original USB coordinator is present as a character device, that no other process holds the serial port, that the SSD root is writable again, and that the MQTT broker reports `healthy`. It then verifies that the configured network parameters — channel, PAN ID, extended PAN ID and network key — match the coordinator's own backup, and that joining is disabled. That comparison runs under `no_log: true` and compares values without ever printing them.

Only then does it archive the existing data directory to a root-only `0600` archive, verify the archive listing, and refuse to continue if the archive is empty or unprotected. The container is **started**, never recreated, and the play waits for a `healthy` health check before confirming once more that pairing is still closed.

The repeat run of this play converged with no changes, which is the acceptance criterion for this play specifically.
