# Engineering decisions

- **Keep a single observable baseline before adding distributed systems.** A modular backend and separate collector keep deployment understandable. The trade-off is that an in-memory stream is not a durable event log.
- **Leave planning in the backlog, execution in the control plane.** Work-item creation is useful without starting a runtime. Prove an entire synthetic execution path before adopting another work-plane framework.
- **Use telemetry with explicit freshness and uncertainty.** Missing samples should not turn into zero resource use or a confirmed shutdown. Profiles, processes, model requests and agent tasks are different observations.
- **Verify integrations at the destination.** A control-path response records acceptance. A readback from the receiving system verifies the narrowly named effect.
- **Separate operator-declared authority from runtime enforcement.** A role name or a prompt cannot establish least privilege. Evaluate isolation at the actual principal and resource boundary.
