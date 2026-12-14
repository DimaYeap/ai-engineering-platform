# GPU worker and on-demand wake

[Infrastructure](../README.md) · [On-demand GPU computing case study](../../engineering/case-studies/on-demand-gpu-computing.md)

The GPU worker is a Windows node used for GPU workloads such as ComfyUI. It is not kept running continuously, so reaching it means waking it first. The wake request is sent by the IoT node, not by the AI hub, because the IoT node is the one machine that is always on anyway.

| File | Purpose |
| --- | --- |
| [`wake-sender.py`](wake-sender.py) | The deployed wake sender, with its target identifiers redacted. It deliberately cannot run until the three placeholders are supplied. |

## Why the packet is sent in spaced bursts

The interesting part of this script is not the magic packet, which is a well-known format. It is the send pattern: four bursts of five packets with three-second quiet intervals between them.

A wireless adapter in a low-power state does not listen continuously. It wakes its receiver in windows and sleeps in between. A single burst of packets can therefore land entirely inside a sleep interval and be lost, which looks indistinguishable from a broken configuration. Spacing the bursts across several seconds means at least one burst overlaps a listening window.

The script also binds explicitly to the sending node's own address rather than letting the kernel choose a source. On a host with more than one interface, an unbound broadcast can leave through the wrong one and never reach the target's network at all.

## What the evidence covers

Two controlled tests established the path, with the sender's own invocation, the target's Windows power event and an SSH readback timestamped separately. The worker woke in about four seconds, and SSH was answering in about eleven. A repeat run of the deploying play reported no changes.

**Only S3 wake has been verified.** Nothing here establishes behaviour from S4 or S5, and an unverified state is not the same as a demonstrated failure. The last line the script prints is deliberate: a sent packet is not a woken machine, and the target's state has to be confirmed separately.

Automatic demand-driven scheduling on top of this primitive is [Priority 2](../../ROADMAP.md#priority-2--ai-infrastructure-and-distributed-computing) on the roadmap and is not deployed.
