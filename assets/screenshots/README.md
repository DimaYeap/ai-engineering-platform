# Screenshots — provenance and redaction record

[Portfolio overview](../../README.md) · [Control center](../../control-center/README.md)

Every image in this directory is a capture of the **real, deployed** system. None is a reconstruction, a mock-up, a synthetic dashboard or a generated image, and none is presented as something other than what it is.

| File | What it shows | Origin |
| --- | --- | --- |
| `acc-overview.png` | The ACC system overview: agent fleet with live status, host CPU and memory, active-task area and compute-node telemetry | Capture of the deployed ACC taken during its documented live acceptance |
| `acc-nodes.png` | The ACC nodes view: all four configured compute nodes with health, utilisation, uptime and reachability | Same acceptance series |
| `acc-3d-office.png` | The deployed 3D office view: per-machine floor zones and racks, per-agent workstations, and the agents' states as reported at capture time — one working, two idle, one runtime offline | Captured live from the running ACC for this documentation |

| `grafana-room-climate.jpg` | Temperature and relative humidity | Cropped panels from the deployed energy dashboard |
| `grafana-power-traces.jpg` | Three hours of power measurements, without series labels | Cropped plot from the same dashboard |
| `grafana-printer-energy.jpg` | Cumulative electrical energy measured at the 3D printer's outlet | Cropped counter from the same dashboard |

## The 3D office capture

Taken from the running application over a read-only view of its existing state. No agent state was altered, no activity simulated, no hardware state touched and no task created; the only interaction was moving the scene camera, which changes nothing but the viewpoint. The capture is cropped to the scene and its state legend, which removes the navigation chrome, and all metadata was stripped.

Nothing in it needed redacting: the scene renders agent names, machine model names and state words, all of which this portfolio already publishes. It shows Atlas working, Kim and Quinn idle, Ava's runtime offline and the GPU worker unreachable — the states actually reported at that moment, not a posed arrangement. The deployed interface is German-language.

## Redaction applied before publication

The two redacted ACC images were edited only to remove content that must not be published. Nothing was added, no value was altered, and no layout was reconstructed.

All three ACC images were reviewed individually. Only `acc-overview.png` and `acc-nodes.png` required content redaction; `acc-3d-office.png` needed none, for the reason given above.

- **`acc-overview.png`** was cropped to remove the smart-plug energy section and the agent token-usage and cost panel. The energy section named each outlet together with the equipment it feeds, which is exactly the mapping this project never publishes. The token panel showed private operational usage and cost.
- **`acc-overview.png` and `acc-nodes.png`** had the hub's host/account string replaced with a neutral label, because it contained the operator's account name.
- **All metadata was stripped** from all three images. Each file is re-encoded from pixel data only, with no EXIF, no text chunks and no colour profile, verified by reopening it and confirming no metadata keys. The repository's own test suite asserts this on every run.

The in-app role badges on the agent cards are the console's own short labels and are worded differently from the role descriptions in this documentation; the documentation tables are authoritative. Ava's card shows the runtime as active, which is consistent with the written status: the runtime is up while automatic dispatch is paused. The node identifiers visible in the captures are model-derived or generic short names with no domain suffix, address or account name.

**All three ACC images** were then re-inspected visually at full resolution, individually, to confirm that no address, MAC address, account name, outlet mapping, private task title or cost figure remains, and that no browser chrome or desktop environment is visible.

Two observations from that inspection are recorded rather than hidden. The nodes view prints `null GB configured hardware` in the unreachable node's card: that is a real formatting defect in our own console, where a missing value should have been rendered as unavailable rather than as a literal `null`. It is left visible because cropping it would also remove the unreachable-node evidence the image is published for, and because concealing a defect in a document about disclosure would be the wrong trade. The same card's display name ends in `(offline / unreachable)`; that text is part of the operator-configured node name, not a telemetry conclusion, and the documentation's narrower statement about what absent telemetry can establish still holds.

The captures are from two different sessions. `acc-overview.png` and `acc-nodes.png` come from the earlier live acceptance series; `acc-3d-office.png` was taken later, specifically for this documentation. The agent states therefore differ between them, which is expected: they are snapshots of a running system at two moments, not one coordinated set.

## Grafana panel crops

The three Grafana images are screenshots of the deployed dashboard. Only the relevant panels or plot areas are included. Cropping excludes the browser, internal addresses, device and outlet identifiers, occupancy data and door/window status. Embedded image metadata was removed. No readings were changed and no hardware was operated for the captures.

## What is deliberately absent

| Not published | Reason |
| --- | --- |
| Project-management captures | The available capture shows workspace, project names and assignments. Redacting all of it would leave nothing informative, so it was dropped rather than published half-blurred. |
| Full Grafana and kiosk views | The complete views combine device and outlet mappings with private room activity. Only selected, cropped panels are published. |
| The earlier demonstration reconstruction and its captures | Not the real system. Using them here would misrepresent a demo as production. They were removed from the current tree but remain retrievable from the earlier published commit, as the [changelog](../../CHANGELOG.md) states. |

Where a view cannot be published safely, this portfolio uses the architecture diagrams instead. The screenshots are supporting evidence; the documentation, not the images, carries the description of the platform.
