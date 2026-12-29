# ForgeMind implementation plan

Build one local Python workspace with separate processes at privilege boundaries. Only the offline development starter is implemented. Follow [tasks](tasks.md) for owners, prerequisites and tests. The [matrix](contracts/traceability.json) records initial ownership. Re-run affected cases at every later gate.

| Component | Package | Responsibility |
|---|---|---|
| ForgeMind Core | `forgemind.core` | Job revisions, capability registry and workflow state |
| ForgeMind Agent | `forgemind.agent` | Bounded planning and local model adapters |
| ForgeMind Guardian | `forgemind.guardian` | Authorization, safety policy, approval and dispatch broker |
| ForgeMind Console | `forgemind.console` | Operator review, local sessions and intervention |
| ForgeMind Print | `forgemind.print` | MCP tools, geometry, profiles, G-code analysis and isolated OctoPrint adapter |
| ForgeMind Verify | `forgemind.verify` | Automated assertions, traceability and evidence preflight |
| ForgeMind Ledger | `forgemind.ledger` | Immutable artifacts, decisions and audit history |

## Execution sequence

| Gate | Implementation and dependencies | Required evidence |
|---|---|---|
| M0 | Development demonstration per [ADR 0002](decisions/0002-m0-demonstration-milestone.md). Needs only SUP-01 separation and the slice threat model. Runs beside P0 and promotes nothing. | M0 exit criteria in the ADR. No acceptance decision is recorded. |
| P0 | Start T23 and T29. Inventory the Mac, isolation, slicer license and controller without device writes. Establish signed fixture and dependency manifests. | Resolve D01–D05 or mark affected capabilities blocked. Verify baseline, rollback and independent review with synthetic records. |
| P1 | Core loads pinned capabilities. Agent negotiates MCP over stdio. Ledger persists immutable hashes and revisions in SQLite. Console shows only authorized job data. Compare local model candidates. | Fake controller receives no writes. Cold boot, model failure, isolation, backup and recovery pass. |
| P2 | Print workers parse bounded STL and exported profiles in isolation. Console reviews units, transform, preset diff and manual handoff. | Reopen the fixture in the qualified slicer and reconcile returned bytes. |
| P3 | Implement a dialect-specific parser and simulator independent of the model. Guardian consumes reports by digest. | Boundary and mutation corpus passes. Ship read-only advisory release without adapter secrets. |
| P4 | Add authenticated approvals, durable single-use journal and isolated adapter. Serialize revocation and dispatch. Reconcile uncertain effects. | Pass simulation including lost replies, then AT-22 with operator present for one qualified tool. |
| P5 | Extend state to both carriages, per-tool extrusion, parking, reach and purge. | Repeat AT-11–22 and sign off each dual configuration independently. |
| P6 | Create a new numbered spec for each extension. Keep its capabilities denied by default. | Re-run affected cases and security, human and verification gates. |

AT-29–31 apply throughout. Use a synthetic procedure for early replay until AT-14 is available. The SRS cross-phase gates take precedence over initial task grouping. Never promote from starter test results. On failure stop promotion, retain evidence, restore the previous qualified bundle and reconcile observed state before new approvals.

## M0 · Ask before you print

**Target workflow, not current capability.** An operator submits a synthetic bracket STL. ForgeMind Print measures it and asks for units. ForgeMind Agent sends measurements only to local `gpt-oss:20b` and proposes orientations. The operator accepts, edits, rejects or defers each one, then exports an oriented STL with a checksum manifest. A print request is refused by ForgeMind Guardian and the recording fake printer receives nothing. Tasks, owners and dependencies are in [tasks](tasks.md). Decisions and exit criteria are in the ADR.

| Component | M0 scope |
|---|---|
| Core | Job revisions, service layer shared by both interfaces, fixed tool list |
| Ledger | SHA-256 blobs, SQLite revisions, append-only decisions, stale invalidation |
| Print | STL inspection in an isolated worker, orientation ranking with fit UNKNOWN, STL export with manifest |
| Agent | Scripted model for tests, live Ollama adapter for the demo, strict output validation |
| Guardian | Refusal only and a recording fake printer. No dispatch code |
| Console | Terminal and loopback Web Console over one service layer |
| Verify | Tests tagged with SHALL and AT IDs, M0 scope manifest, documentation integrity tests |

M0 targets [partial scenarios](contracts/m0-scope.json) only. It completes none and does not replace P0. T10 and T26 still wait for their P1 entry criteria before promotion.

While M0-S2 remains open, [M0-21](contracts/m0-interfaces.md#synthetic-bracket-rehearsal-m0-21)
rehearses the operator flow using a fixed mathematical shape only. It adds
no dependency or privilege. It does not enable STL processing, replace
M0-06 through M0-14 or change any exit criterion in ADR 0002. GEO-02 still
applies before processing files on a Mac or a dedicated server.

[M0-22](contracts/m0-interfaces.md#optional-bracket-suggestion-m0-22)
adds an opt-in advisory step solely to that fixed fixture. The default
remains manual. Use the scripted source or a recording fake during development;
only the owner runs the optional pinned loopback experiment under ADR 0002.
It adds no packages and is not the general planner or qualified model path.

M0-S1 uses a [separate development tool](../../tools/m0_s1.py), not a
Console operation. The benchmark shares the measurement filter, pinned
transport, schema and proposal validator with M0-22. It adds no packages.
Only the owner runs the [live procedure](VALIDATION.md#m0-s1-operator-only-benchmark);
the development suite exercises the workload with recording fakes.

[ADR 0004](decisions/0004-synthetic-preparation.md) separates the aborted
first control (zero scored trials) from six later summaries (120 scored
trials). Both low-thinking settings yielded 20/20 correct. Low / 1.0 had
the lower observed p95 for both first generated and first answer chunks.
The control outcomes, full memory-pressure history and a retained run
archive are not established. The contact-first benchmark did not test
operator-selected priorities or qualify a model.

### Fixed-bracket development work · M0-23 and M0-24

- **M0-23** depends on M0-21 and M0-22. ForgeMind Core compares ideal
  contact or height by explicit priority. Check any suggested face and
  citation independently, explain the tradeoff from ForgeMind Ledger
  measurements and keep manual review available. Only for this opt-in
  experiment, ADR 0004 recommends low thinking, temperature 1.0, a
  4,096-token context and a 512-token generation cap. M0-22 retains low
  thinking and temperature 0.1. The no-argument rehearsal stays manual.
- **M0-24** depends on M0-23, M0-S3 and M0-02. Add a single-session
  loopback view of the same preparation service with a one-time terminal
  code, side-by-side review, a 3D camera and volatile DEV history. This
  does not implement M0-13 persistent login or prove interface parity.

The [contract](contracts/m0-interfaces.md#synthetic-preparation-m0-23-and-m0-24)
and [replay steps](VALIDATION.md#synthetic-preparation-replay) describe
expected behavior, not recorded test results. No file handling, devices or
new privileges. M0-S2 still blocks M0-06. M0-10 through M0-15, the owner
smoke run and all [M0 exit criteria](decisions/0002-m0-demonstration-milestone.md#m0-exit-criteria)
remain separate obligations.

## First vertical slice

Per ADR 0002 this slice is the core of M0 and does not wait for the P0 inventory. Implement a unitless cube as an immutable job revision. Require explicit units, compute extents and display blocked action reasons in Console. Probe changes one dimension and removes the machine record. Assert that all paths leave the controller request list empty. Use the in-memory Guardian prototype only for policy experiments until identity, storage and concurrency controls pass.
