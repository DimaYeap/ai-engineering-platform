# Research pipeline diagnostics

[Portfolio overview](../../README.md#engineering-case-studies) · [Platform status](../../PROJECT_STATUS.md)

## Problem

A replay that returns only `HOLD` hides where the decision pipeline stops. Treating output volume as a success metric would have obscured the actual bottleneck.

## Engineering Decision

Kim used an isolated development replay against a fixed baseline. The diagnostic work examined decision stages and attached stop reasons rather than interpreting the outcomes as a performance test.

## Implementation

The replay retained its historical input provenance, recorded the evidence delivered to the decision stage, and counted failures by category. The baseline remained separate from the diagnostic artifacts. A pilot checked how far evaluations progressed through the decision funnel.

## Agent Contributions

Kim produced the diagnostic run, provenance checks and result breakdown. Quinn’s simulation work is a separate validation path and is not the source of these counts.

## My Role

I set the project scope and assess what evidence is sufficient for the next stage. I treat the result as a debugging lead, not as evidence of strategy performance.

## Validation and Results

The full development run recorded **4,656** evaluations, all `HOLD`: **3,977** stopped at evidence grounding and **679** stopped because required plan facts were missing. The pilot also stopped before the risk stage. The result identifies two concrete upstream inspection points; it is not historical performance or out-of-sample validation.

## Lessons Learned

A categorical stop reason is more actionable than a single aggregate outcome. Preserve the baseline so a later regression can test an explanation rather than move the goalposts.
