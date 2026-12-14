# Decision record: the 3D office view is described but not published

[Engineering case studies](../case-studies/agent-control-center.md) · [Control center extracts](../../control-center/README.md) · [Security](../../SECURITY.md)

## Context

The Agent Control Center has a second view beside the dashboard: a 3D office in which each machine is a zone and each agent has a desk, with state shown through posture, screen, floor ring and an overhead sign. It is deployed, it is driven by the same live state model as the dashboard, and it runs on the kiosk. It is a real part of the platform.

It is nevertheless absent from this repository, in source and in screenshots. This record explains why, because an unexplained gap looks worse than a documented one.

## What the rights review established

| Component | Finding | Rights status |
| --- | --- | --- |
| Three.js dependency | Version 0.187.0, vendored unmodified from the npm package, MIT licence file present alongside it | **Clear.** MIT, attribution retained. |
| 3D models, textures, fonts | **None exist.** The directory contains only source files. There is no model, image, font or binary asset of any kind. | **Not applicable.** Nothing to license. |
| External asset loading | None. No texture, model or font loader is used, there is no network fetch and no CDN reference. The room is generated entirely from library primitives and colour values read from the dashboard's own CSS variables. | **Clear.** No third-party content is pulled in at runtime. |
| The scene code itself | Documented as carried over from the owner's own earlier archive of this project. It arrived in a single commit, carries no third-party copyright header, no attribution and no licence marker, and the referenced archive could not be located to confirm the lineage independently. | **Unresolved pending the owner's confirmation.** |

## Decision

Publish nothing from the office directory until the owner confirms the scene code's lineage.

The reasoning is deliberately asymmetric. A dependency's licence says nothing about the work built on top of it, so "Three.js is MIT" was never going to answer this question. The absence of any asset file removes the hardest part of the problem — there are no textures or models whose origin would have to be traced one by one — and no evidence of third-party origin was found. What remains is a documentation claim that has not been independently corroborated, and a claim is not a clearance.

Publishing a screenshot would disclose the scene exactly as surely as publishing the source, so captures of this view are excluded on the same grounds.

## What was explicitly not done

No replacement renderer was written, and no substitute office was generated. Building a lookalike to fill the gap would put an invention in the place of the real system, which is the opposite of what this portfolio is for.

## Consequence

The view is described in prose and in the [ACC case study](../case-studies/agent-control-center.md), where it matters architecturally: it consumes the same exported state as the dashboard rather than assembling its own agent inventory, which is why the two views cannot disagree. That design point survives intact without the code.
