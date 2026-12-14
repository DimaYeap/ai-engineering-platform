# Ansible

[Infrastructure](../README.md) · [Reproducible infrastructure case study](../../engineering/case-studies/reproducible-infrastructure.md)

| File | Purpose |
| --- | --- |
| [`iot-stack.yml`](iot-stack.yml) | The playbook that deploys the IoT core services in dependency order |

## Secret handling

Secrets are SOPS-encrypted with age and committed in encrypted form. The playbook decrypts them on the control host, into memory, and hands them to the roles as a fact. Three properties follow from doing it this way:

- No plaintext secret is written to disk, on the control host or the target.
- The decrypt task and the fact that receives it both run under `no_log: true`, so values do not reach Ansible output or logs.
- `changed_when: false` and `check_mode: false` on the decrypt step keep it out of change reporting, which is what makes a dry run usable.

Encrypted inventories, recipients and the key material itself are not published.

## Service boundary

Core services run as Ansible-managed Docker Compose projects. A separate app platform handles convenience applications. That split is intentional: core services are reproducible from Git and recoverable without a UI, while convenience apps may be installed and removed interactively without affecting anything the platform depends on.

## Idempotence as the acceptance criterion

A role counts as accepted when a repeat run reports no changes. Reaching that was not automatic, and two of the fixes are preserved in the published Mosquitto role because they are the kind of thing that is easy to get wrong:

**File ownership that the container's entrypoint rewrites.** The Mosquitto image chowns everything under its config directory to its own service user. Deploying those files as `root` means Ansible reverts the ownership on every run and reports `changed` forever. The role deploys them as the container's UID directly.

**A password file with a random salt.** `mosquitto_passwd` generates a new salt each run, so the file always differs and a file comparison always reports a change. The role instead stores a checksum of the secret material and rebuilds the password file only when that checksum changes. Permission enforcement sits outside the rebuild block, because the hashing step resets the owner to root and the container would then fail with "Unable to open pwfile".

Both are real convergence bugs found by actually running the play twice, which is the only way they surface.

**Boundary:** second-run convergence is a statement about the specific play that was run on the day it was run. It is not a claim that every role in the repository currently converges.
