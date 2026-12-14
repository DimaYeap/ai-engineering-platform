# Security design

| Control | Observed or historically tested | Not established |
|---|---|---|
| Least privilege | Read-only telemetry paths and selected server-side authorization checks | End-to-end least privilege across downstream integrations |
| Separation of duties | Operator approval; dispatch, infrastructure and specialist ownership are distinct roles | Roles alone do not enforce permissions |
| Isolation | Historical acceptance tested one bounded worker and read-only handoff | General runtime isolation or current authorization for private-data access |
| Secrets | Infrastructure uses protected configuration and secret references | No credentials, policy internals or runtime configs are distributed |
| Audit | Historically tested records for selected allowed and denied actions | Not an immutable or independently witnessed ledger |
| Human approval | Selected actions and historical bridge paths checked explicit approval | No universal, signed approval protocol demonstrated |

A worker-level test does not establish a platform-wide security boundary or current authorization for private datasets. Planned progression: document the threat model, enforce scoped identities, require approvals at the action boundary and verify negative cases with synthetic inputs.
