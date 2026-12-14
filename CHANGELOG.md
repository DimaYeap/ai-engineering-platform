# Documentation changelog

[Portfolio overview](README.md)

## December 14, 2026 — 3D office view published

- Published the deployed 3D office view: scene, React wrapper, stylesheet and type declaration, with Three.js vendored locally under MIT and its licence retained verbatim. The scene was generated with Claude at the project owner's direction and integrated by Atlas; that attribution travels in every file header.
- Resolved the renderer provenance decision record. The scene is procedural with no external model, texture or font, and loads nothing from the network; those properties are now asserted by the test suite.
- Added a live capture of the running 3D view, taken read-only without altering any agent or hardware state.
- Corrected four statements: the security disclosure paragraph now describes the material actually published; the GPU worker is described by observed telemetry rather than an inferred power state; the shared-state guarantee is stated as structural rather than frame-synchronous; and CI now runs the published adapter tests alongside the documentation checks.

## December 14, 2026 — final portfolio structure

- Rebuilt the repository around the full platform instead of the Agent Control Center alone, and adopted the final documentation layout with architecture, agents, engineering, inference and case-study sections.
- Published the agent planning in full: four existing agents, eleven planned roles and two open system components, with planning-stage frameworks and execution modes kept distinct from deployment.
- Adopted a three-level roadmap prioritization with cross-phase requirements, and mapped the eight documented development areas onto it.
- Replaced the internal approval label with a plain-language scoped data-owner approval, replaced the internal 3D navigation path with the 3D office view, and marked operational access to the research export as Blocked while its mount is inactive.
- Moved most status caveats from the ACC and inference sections into Known Limitations, keeping qualifications in place only where omitting them would mislead.
- Removed the earlier synthetic dashboard reconstruction, the offline example programs and their captures, badges, tests and CI job, because they do not represent the real platform. They were removed from the current tree, not from history: the earlier published commit still contains them and they remain retrievable with `git show`. They were honestly labelled as reconstructions at the time and are disowned here rather than disguised.

## December 14, 2026 — local documentation review candidate

- Expanded the initial README into a platform portfolio, with a transparent account of human ownership and agent contributions.
- Split the eight engineering studies into linked detail pages and separated deployed architecture, historical acceptance, current operation and target design.
- Added a component status matrix, an eight-area roadmap, and disclosure boundaries. Removed internal account labels and protected-power mappings from the candidate.

## Earlier portfolio snapshots

- Documented the deployed baseline and separated it from the proposed control plane; summarized historical engineering evidence without publishing operating artifacts.

Documentation only. These entries do not represent a software release, a deployment or a publication.
