# Controlled read-only data release

[Portfolio overview](../../README.md#engineering-case-studies) · [Platform status](../../PROJECT_STATUS.md)

## Problem

Quinn needed historical inputs for research without gaining write access to Kim’s source pipeline. Merely labeling a usage path “read-only” would not have enforced that boundary.

## Engineering Decision

We chose a dedicated unprivileged research worker and a read-only SquashFS snapshot. The source permissions did not allow direct reads by that separate identity, so a verified export was preferable to changing the original files. The technical boundary and Kim’s release decision were separate gates.

## Implementation

Atlas provisioned the worker and the read-only export through Ansible. The export’s manifest links back to input provenance. Acceptance ran under the worker identity and exercised expected reads and denied writes without changing canonical data.

## Agent Contributions

Atlas implemented and checked the isolation. Kim independently checked the mounted contents and recorded a scoped data-owner approval. Quinn documented the consumer-side requirements for the research handoff.

## My Role

I defined the permitted collaboration and required read-only access. I left dataset release authority with Kim and did not treat a successful mount as permission to use data.

## Validation and Results

Atlas recorded **28/28** expected access-test outcomes under the worker identity. Kim independently verified **112,358 of 112,358** listed files against the export checksum list, re-checked manifest and provenance lineage, and ran **15 of 15** own worker probes confirming that reads were permitted while create, modify, delete, rename and ownership changes failed on the read-only filesystem.

Kim then recorded a scoped data-owner approval in a versioned, append-only approval record that supersedes its blocked predecessor. The approval is deliberately narrow, and the record binds it by identity and content rather than by description:

| The approval is bound to | Verified on December 14, 2026 |
| --- | --- |
| One named consumer worker identity | Still the only approved consumer |
| One export snapshot, by manifest and tree digest | Digests unchanged in the record |
| **18 of 139** candidate pair-years — nine currency pairs across two calendar years | Scope unchanged |
| Raw hourly tick data only, with no derived bar series and no later calendar years | Scope unchanged |

On the same date the export mount unit was loaded but inactive, so the snapshot was not mounted. Operational access is therefore **Blocked**: the approval record remains valid for exactly that worker and snapshot, but the data cannot currently be read at all. The readback established no usable access, no newly authorized scope and no historical run.

One boundary is recorded in the approval itself: Atlas reported a digest for the backing image, but the data owner could not independently re-hash that root-owned container. The release evidence is the fully verified *mounted content* together with its manifest and source lineage, so byte identity of the image is not claimed as independently confirmed.

## Lessons Learned

A permission check answers what an identity can do; a release gate answers what it may use. Neither proves isolation of an entire agent runtime.

## Next Steps

Before any historical research run, mount the snapshot, verify the mounted content and its correspondence to the approval record, then check research-specific gates and current authority without restarting a worker as part of the evidence check. If the mount or the content digests drift, the recorded approval no longer applies and the data owner has to decide again.
