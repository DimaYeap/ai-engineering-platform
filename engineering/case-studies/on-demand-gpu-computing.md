# On-demand GPU computing

[Portfolio overview](../../README.md#engineering-case-studies) · [Platform status](../../PROJECT_STATUS.md)

## Problem

The Windows GPU worker is useful for burst workloads such as ComfyUI. Remote startup also needs evidence: an SSH reply after a wake packet does not by itself identify what woke the machine.

## Engineering Decision

We used Wake-on-LAN over the Realtek RTL8723B USB Wi-Fi adapter, with the Raspberry Pi as sender. We distinguished packet delivery on an awake machine from actual resume out of S3.

## Implementation

Atlas packaged the sender with Ansible. Tests began with the worker asleep and a quiet control interval. After the Pi sent the packet, Atlas correlated the Windows power event and the USB device chain with SSH reaching the worker again.

## Agent Contributions

Atlas configured and tested the wake sender, gathered Windows and network evidence, and verified the Ansible repeat run.

## My Role

I set the on-demand requirement and retained human control over power-state changes and disruption to GPU jobs.

## Validation and Results

Two controlled S3 tests succeeded. In the deployed-sender run, the Windows wake event followed invocation by about **four seconds** and SSH returned about **eleven seconds** after invocation. Windows attributed both resumes to the AMD USB controller hosting the Wi-Fi adapter. The sender play repeated with `changed=0`. **Only S3 wake has been verified.**

## Lessons Learned

Keep trigger, resume and workload readiness separate. Each needs its own observation before an automated scheduler can rely on it.

## Next Steps

Use the demonstrated wake capability as an input to planned GPU resource scheduling. Refresh S3 acceptance before relying on it; scheduling is not deployed.
