# ForgeMind — Secure Local Agentic AI Platform

**Software requirements specification · v0.4 · 2026-12-25 · Proposed baseline for owner review**

Target repository path `specs/001-local-print/spec.md`. Owner and release authority are the local operator. This is a build specification. No hardware, licenses, printer limits or acceptance results have been verified. All tests start pending.

### ForgeMind component names

| Component | Package | Responsibility |
|---|---|---|
| ForgeMind Core | `forgemind.core` | Job revisions, capability registry and workflow state |
| ForgeMind Agent | `forgemind.agent` | Bounded planning and local model adapters |
| ForgeMind Guardian | `forgemind.guardian` | Authorization, safety policy, approval and dispatch broker |
| ForgeMind Console | `forgemind.console` | Operator review, local sessions and intervention |
| ForgeMind Print | `forgemind.print` | MCP tools, geometry, profiles, G-code analysis and isolated OctoPrint adapter |
| ForgeMind Verify | `forgemind.verify` | Automated assertions, traceability and evidence preflight |
| ForgeMind Ledger | `forgemind.ledger` | Immutable artifacts, decisions and audit history |

ForgeMind Print runs its privileged adapter separately from its unprivileged MCP workers. Only ForgeMind Guardian can authorize dispatch. Forge is a development persona. ForgeMind Agent is the runtime planner.

## 1. Product and release boundary

An operator asks “Can I print this bracket with the material I have?” The Mac checks the actual file, reports missing facts, offers orientations and settings with reasons, and produces a reviewable Simplify3D profile. The operator slices locally, inspects the preview and returns the exact machine file. A deterministic service checks it before any printer transfer. A separate human decision controls each action. A repeat job reuses evidence and settings but requires fresh checks and consent.

The first useful release ends at reviewed G-code with read-only printer status. The first hardware release adds supervised single-tool printing on the independent dual machine. Independent two-tool jobs follow a separate qualification gate. Duplication, mirrored printing, arbitrary firmware commands, automatic retries of prints, unattended operation, remote internet access, self-updating agents and safety certification are outside this baseline.

**Interpretation.** Each numbered SHALL is binding for its applicable phase. Proposed numeric defaults become acceptance targets on adoption. They are software limits, never printer settings. Missing machine facts block affected operations. “Qualified” means evidence for a specific hardware, firmware, configuration and software combination reviewed and signed off locally by the operator. MCP means Model Context Protocol. FFF here denotes a Simplify3D process profile. SDD means specification-driven development.

### 1.1 Security by design and human-in-the-loop control

These principles govern every phase and every future MCP service. The agent may inspect data and prepare reversible drafts within an operator-authorized task. The operator decides what to adopt and whether to act. Deterministic policy can veto any decision. Human approval cannot make a blocked operation permissible.

| Decision point | Human responsibility | Behavior without a decision |
|---|---|---|
| Task intake | Confirm objective, permitted files, units and material assumptions | Allow inspection only within the granted scope |
| Design review | Accept or edit orientation, process mapping and profile changes | Keep as draft |
| Slice review | Inspect toolpaths, confirm effective settings and review findings | Withhold transfer |
| Device action | Review one exact operation and its current consequences | Send nothing |
| Incident or uncertain outcome | Inspect physical state and reconcile evidence | Freeze conflicting actions and preserve direct intervention |
| Release or privilege change | Review risk, permissions and test evidence | Retain the last approved configuration |

### 1.2 Security by design

- **SEC-01** Before implementing a capability or changing a trust boundary, the maintainer SHALL document assets, data flows, actors, abuse cases, physical consequences, controls, residual risks and negative tests. Cover at least malicious files, prompt injection, stolen sessions, compromised dependencies, unauthorized LAN clients and controller substitution. Link each material risk to an owner and acceptance evidence.
- **SEC-02** The platform SHALL enforce least privilege at the operating-system and application layers. Separate worker, inference and adapter access rights. Deny unlisted reads, writes, network destinations and tool calls by default. A worker compromise SHALL confer no access to credentials, policy files, approval records or device interfaces. Verify enforcement independently of the UI.
- **SEC-03** The system SHALL minimize data supplied to each model and tool to the authorized task. Pass derived measurements instead of raw files when sufficient. Exclude secrets and unrelated job data from inference, diagnostics and exports. Record the categories disclosed and destination without logging sensitive payloads.
- **SEC-04** The release process SHALL require reviewed changes, locked dependency verification, secret scanning, static analysis and vulnerability assessment using a dated offline advisory snapshot. Block release on unresolved critical findings or high-severity findings affecting authorization, isolation or physical control. Record other accepted risks with human owner, rationale and review deadline.
- **SEC-05** The platform SHALL provide a local incident mode that revokes outstanding grants, disables new automated work and device dispatch, preserves audit evidence and displays independent physical intervention instructions. Require an authenticated maintainer to review integrity, rotate affected credentials, reconcile controller state and record recovery before re-enabling writes. Entering incident mode does not stop existing motion.
- **SEC-06** A change to permissions, model packages, MCP executables, safety policy or machine qualification SHALL require a human maintainer to review a versioned diff, affected capabilities, test results and rollback plan before activation. Invalidate dependent approvals and record the decision. Neither the agent nor a plugin may grant itself privileges.

## 2. Deployment and trust boundaries

| Mode | Physical topology | Permitted claim |
|---|---|---|
| L — initial | Mac and printer controller on a restricted LAN with enforced ingress and egress rules. Other infrastructure may have upstream links. | LAN-isolated runtime. A connected Mac with only an application firewall has weaker assurance. |
| G — optional | Dedicated Mac, controller and private switch with no physical or wireless route to external networks. Controlled media crosses the boundary. | Physically air-gapped enclave only while physical controls hold. |
| D — development | Internet-capable VS Code and GitHub Copilot with synthetic data and a fake printer | Connected development only. Never part of G. |

A private IP address, unplugged WAN cable on a dual-homed Mac, VLAN or cloud-disabled model alone cannot establish G. If the current Mac must stay online for ordinary use, run a separately isolated guest with a dedicated printer network and document host exposure, or use a dedicated offline host. Guest isolation does not protect against the host administrator. Validate inference performance inside the chosen boundary.

~~~text
D: connected build + review -> signed release bundle -> offline intake
                                                        |
L/G: Mac                                                v
  operator -> local UI -> workflow manager + MCP client -> local model adapter -> Ollama
                 |                  |
                 |                  +-> stdio print MCP -> isolated geometry / FFF workers
                 |                                     -> deterministic validator
                 |                                     -> read-only status proxy
                 +-> trusted approval UI -> policy broker -> exclusive OctoPrint adapter
                                  |                              |
                    local job ledger + immutable blobs           +-> controller -> M3-ID
  operator <---- reviewed file exchange ----> licensed local Simplify3D 5.x
~~~

**Trust model.** Treat user files, filenames, retrieved notes, model responses, tool descriptions, profiles, slicer output, printer messages and LAN peers as untrusted. Trust the reviewed policy, validator, OS isolation, broker, operator identity and qualified controller for their stated functions. A compromised controller can lie about state or alter motion. Static analysis cannot detect every obstruction, lost step, wiring fault or thermal failure. Firmware protections and direct operator intervention remain essential.

### 2.1 Network and supply chain

- **NET-01** The installation SHALL record mode, interfaces, routes, host ownership, permitted endpoints and enforcement points. L SHALL default deny inbound and outbound IPv4 and IPv6 for the runtime, allowing only loopback, local IPC and the adapter’s pinned controller address and port. Block external DNS, proxies, tunnels, discovery relays and fallback networks. Apply equivalent egress controls to the controller and slicer.
- **NET-02** G SHALL require a recorded inspection of cabling, switch uplinks, radios, tethering, shared storage and alternate interfaces at commissioning and after changes. Disable or remove external connectivity and prohibit simultaneous connections to D. Downgrade the isolation claim and inhibit writes on failed attestation.
- **NET-03** The UI SHALL bind to loopback by default, enforce allowed Host and Origin, local login, CSRF protection and 15-minute idle expiry. Optional LAN viewing SHALL require authenticated TLS, named clients and read-only authorization. Keep approval local to the Mac.
- **NET-04** Runtime components SHALL function after cold boot without public DNS, cloud login, model pulls, remote fonts, analytics, online updates or cloud tools. A missing entitlement or dependency SHALL identify the unavailable capability and leave independent local features usable.
- **SUP-01** D SHALL use a separate workspace and identity with synthetic fixtures, no production mounts, network route to the printer, production MCP registration, real designs, prompts, logs, keys or backups. Treat Copilot context as externally processed. On shared hardware, separate development and offline sessions, unmount protected volumes and verify isolation before startup. Shared online hardware is ineligible for G.
- **SUP-02** A connected staging system SHALL assemble architecture-specific installers, locked dependencies, model files, licenses, offline documentation, checksums, software bill of materials, test fixtures and rollback package. Record origin, version, digest and redistribution rights. Provision proprietary software separately under its license.
- **SUP-03** Intake SHALL scan controlled media with autorun disabled, verify a signed manifest against a separately installed trust anchor, verify each digest and reject unexpected, incompatible or missing files. Install without network access into a new versioned location. Preserve the previous release and a compatible data snapshot until offline smoke tests pass.
- **SUP-04** The operator SHALL qualify activation, restart and continued offline use of the exact Simplify3D build under its license terms. If unavailable, retain profile advice and validated file import from an approved offline slicer station. Do not reconnect production for activation. If no licensed offline slicing path exists, mark slicing blocked.

## 3. Agent platform and MCP contract

Suggested initial implementation uses a native Apple Silicon local service, Python with locked dependencies, a server-rendered local UI, SQLite transactions, a content-addressed directory and subprocess MCP over stdio. These choices can change via an architecture decision record. Keep printer policy outside model prompts and reusable platform code independent of printer terminology.

- **PLT-01** The platform SHALL maintain a local capability registry with service ID, pinned executable digest, protocol revision, schema version, allowed roles, resource limits and side-effect class. Reject unknown servers, incompatible initialization and dynamically supplied tools.
- **PLT-02** The orchestrator SHALL turn operator intent into a visible bounded plan with inputs, assumptions, proposed calls, results and unresolved questions. Limit each turn to eight calls, two replans and 120 seconds excluding human waits. On exhaustion or cancellation stop scheduling work and preserve completed evidence.
- **PLT-03** The inference adapter SHALL support local Ollama with configurable model identifier, immutable content digest, context budget, timeout and structured output schema. Bind to loopback, disable cloud features including via OLLAMA_NO_CLOUD=1 where supported, and allow only provisioned local models. Reject remote endpoints and missing digests.
- **PLT-04** Qualification SHALL compare a locally packaged GPT-OSS 20B candidate and at least one Qwen3 candidate such as 8B or 14B using identical prompts and tool schemas. Record quantization, license, memory pressure, latency, schema validity and factual errors. Select the smallest passing candidate meeting operator quality needs. Never infer trust from model family or cost.
- **PLT-05** The service SHALL validate structured proposals against strict schemas and policy, reject extra fields and fabricated references, distinguish measured facts from estimates and cite source artifact IDs for recommendations. Treat embedded instructions as data. No model-generated shell, script execution, arbitrary URL, raw SQL or printer command facility is permitted.
- **PLT-06** Model outage SHALL leave manual job creation, inspection, validation, status, trusted controls and audit access available. Switching models SHALL preserve job artifacts and record new provenance without changing permissions.
- **MCP-01** The MCP client and service SHALL negotiate a pinned supported revision, expose only authorized tools through discovery, validate every invocation independently and return bounded structured results. Use stdout only for protocol traffic and redact diagnostics on stderr.
- **MCP-02** Each call SHALL carry a request ID, job ID and expected revision. Derive identity from trusted session context. Resolve opaque artifact IDs within the job, deny traversal, links and cross-job access, and reject stale revisions. Mutating local calls SHALL deduplicate by request ID and input digest.
- **MCP-03** The service SHALL implement the following minimum logical tools. The agent can prepare a proposal only. The broker’s approval and execution interfaces SHALL be unreachable from MCP, even by direct invocation.

| Tool | Additional required inputs | Structured success result |
|---|---|---|
| geometry.inspect | model ID, units decision | report ID, dimensions, findings |
| geometry.orient | report ID, machine revision, allowed rotations | ranked transforms, fit and tradeoffs |
| profile.propose | baseline ID, material IDs, mode, transform ID | patch ID, rationale, unknowns |
| profile.render | reviewed patch ID, baseline digest | candidate ID, semantic diff ID |
| slice.prepare | geometry IDs, candidate ID, process map | handoff manifest ID, checklist |
| gcode.validate | machine file ID, manifest ID, policy revision | verdict, report ID, blocking lines |
| printer.status | printer ID | timestamp, state, temperatures, selected file, freshness |
| action.propose | action enum, target ID, report or active job ID | non-executable review ID |
| job.history | cursor, page size | authorized event summaries, next cursor |

- **MCP-04** Responses SHALL include request ID, revision, typed result or error, warnings and evidence IDs. Distinguish INVALID_INPUT, NOT_AUTHORIZED, STALE, UNSUPPORTED, LIMIT, OFFLINE, BLOCKED and UNKNOWN_OUTCOME. Never convert a timeout into success. Page history at 100 records maximum.

## 4. Job evidence and geometry

- **DAT-01** The store SHALL retain immutable SHA-256-addressed originals and derivatives. Each job revision SHALL link operator, intent, timestamps, units, transforms, material lots if known, machine snapshot, profile and patch, slicer build, G-code, validator version, findings, model digest if used, approvals, remote identity and outcome. Mark unavailable values explicitly.
- **DAT-02** Any changed dependency SHALL invalidate downstream reports and pending approvals through recorded dependency links. Repeat jobs SHALL create a new revision with new state checks. Preserve the original execution record.
- **DAT-03** The service SHALL use OS-protected secrets, encrypted local storage and backups, role-restricted append-only audit events with integrity checks and redacted exports. Default to no persistent raw chat and 90 days for completed job artifacts pending owner review. Retain active jobs, audit metadata and held records. Record deletions and prevent reuse of missing evidence.
- **GEO-01** Intake SHALL accept binary and ASCII STL, verify content independently of extension, quarantine malformed data and require explicit scale and units for unitless geometry. Reject nonfinite coordinates, empty geometry and unsupported formats. Optional 3MF support SHALL constrain archive expansion, reject external references and preserve object transforms and units.
- **GEO-02** Workers SHALL run without network or credentials under initial limits of 100 MiB input, two million triangles, 2 GiB worker memory and 60 seconds per analysis. Terminate safely on excess and report the limit. Never overwrite input or silently repair mesh defects.
- **GEO-03** Inspection SHALL report millimetre bounds, triangle and component counts, degenerate faces, open and nonmanifold edges, orientation inconsistencies and self-intersection coverage. Report volume only when defensible. Flag unresolved topology and require documented remediation for blocking defects.
- **GEO-04** Orientation ranking SHALL compare the submitted orientation and at least two distinct alternatives when feasible. Show transformed extents, contact area, overhang and support estimates, layer direction relative to stated loads, quality tradeoffs and clearance margins. Label heuristics and retain the exact chosen transform.
- **GEO-05** Placement SHALL check all parts, support allowance, adhesion features, prime or purge structures, clips, excluded regions and mode-specific tool reach. Recheck actual sliced paths independently. Unknown clearance SHALL prevent a fit guarantee and execution.

## 5. M3-ID and Simplify3D 5.x

- **MCH-01** Commissioning SHALL create a reviewed machine record from the actual unit, vendor guidance, calibration evidence and known-good exports. Require device identity, controller endpoint, firmware build and dialect, coordinate system, homing behavior, axis and feed limits, bed polygon, Z range, tool mapping, nozzle sizes, offsets and their owner, parks, carriage envelopes, minimum separation, thermal limits, material constraints and enabled modes. Store units and evidence per field. No generic M3 defaults.
- **MCH-02** The policy SHALL distinguish single active tool with parked peer and independent dual operation. Qualify each allowed tool and mode separately. Reject duplication, mirror, unrecognized mode switches, ambiguous offset application and unverified parking behavior. Model both carriages even for one-tool jobs.
- **MCH-03** A dual job SHALL require explicit part or region to process to physical tool mapping, verified nozzle alignment, compatible material and bed ranges, inactive-tool standby, purge and ooze strategy, collision-free transitions and verified start and end sequences. Block missing or conflicting assignments.
- **FFF-01** Profile management SHALL import a known-good .fff export from the installed build per qualified configuration, preserve original bytes and fingerprint its structure. Parse recognized XML safely with DTDs, external entities and network access disabled. Reject unknown layouts for automated editing.
- **FFF-02** A proposal SHALL be a typed patch of allowed fields with scope, old and new values, units, bounds, source and rationale. Cover layer height, shells, infill, support, adhesion, speed, cooling, retraction and temperature only where individually mapped and qualified. Check material, nozzle, machine and process constraints together, including unit conversions and preset overrides.
- **FFF-03** Rendering SHALL apply only reviewed changes to a copy with a unique name, preserve unknown fields and ordering where meaningful, and protect tool definitions, offsets, scripts, post-processing and connection settings. Reject ambiguous matches or unexpected semantic changes. Never activate a profile automatically.
- **FFF-04** The operator SHALL verify import, effective settings after material and quality selections, tool assignments and re-export against the intended semantic diff for each supported build and mode. If mapping or round-trip fails, provide a manual settings worksheet and require a reviewed re-export before qualifying that profile.
- **SLC-01** The default handoff SHALL package exact oriented geometry, profile or worksheet, process map, target build, checksums and local instructions. Require the operator to import copies, confirm scale and placement, inspect all processes and scripts, preview every tool change and first and final layers, then save G-code locally without sending it to the printer.
- **SLC-02** Re-entry SHALL capture the returned bytes, slicer identity, reviewed settings, preview acknowledgement and manifest association. Manual association is an operator assertion, not proof of slicer provenance. Changed placement or settings SHALL require reconciliation and a new revision. No file watcher may trigger upload.
- **SLC-03** Automated slicing SHALL remain disabled unless a documented licensed offline interface is demonstrated for the exact installed release with repeatable fixture results, bounded execution and equivalent review. On failure discard incomplete output and return to manual handoff. No assumed CLI or GUI automation dependency.

## 6. Deterministic machine-file gate

- **VAL-01** The validator SHALL read every byte of the exact returned file with a versioned firmware-specific parser. Enforce file and line limits, supported encoding, numeric grammar, comment rules and command allowlist. Reject malformed tokens, duplicate parameters with ambiguous meaning, nonfinite values, unknown commands, unsupported macros and unmodeled effects. Never trust slicer comments as state.
- **VAL-02** Simulation SHALL track known initial conditions, homing, units, absolute and relative axis and extrusion modes, coordinate resets, feed, tool selection, per-tool extrusion, retractions, offsets, fans, bed and nozzle targets and parking. Reject motion with unresolved state. Model arcs including extrema or reject them. Treat firmware-specific mode interactions explicitly.
- **VAL-03** Every movement, including non-extruding travel, homing routines, tool changes, purge, start and shutdown, SHALL satisfy qualified swept-volume, separation, reach, Z, speed and extrusion constraints. Account for both tool bodies, parked peer, shared axes and known obstacles. Reject unsupported paths or uncertainty about a required constraint.
- **VAL-04** The gate SHALL enforce qualified heating, wait-before-extrusion, allowable material ranges, standby and safe shutdown sequences. Reject configuration persistence, firmware updates, disabling protections, arbitrary file operations and unapproved overrides. Commanded heat does not establish actual temperature.
- **VAL-05** Each report SHALL contain PASS, WARN or BLOCK, line and command context, violated rule, observed and permitted values, file digest, machine and policy revisions, coverage and remediation. Only PASS or explicitly acknowledged non-safety WARN may proceed. Safety uncertainty always blocks. No override of BLOCK.
- **VAL-06** The adapter SHALL verify that OctoPrint scripts, plugins, communication transformations, pause and cancel hooks and firmware configuration match the qualified snapshot. Disable or separately qualify every source of injected commands. Block execution on drift or inability to establish the effective command path.

## 7. Human authority and OctoPrint

| Role | Maximum authority |
|---|---|
| Viewer | Read authorized summaries |
| Planner or model | Inspect, propose, generate local candidates |
| Local operator | Review evidence, authenticate and approve one action |
| Maintainer | Qualify configurations and releases. No implicit print authority |
| Broker and adapter | Enforce policy and dispatch the one approved operation |

- **ACT-01** Integration SHALL start read-only with a dedicated least-privilege OctoPrint identity. Keep write credentials exclusively in the adapter. Verify endpoint identity using pinned TLS or an authenticated local gateway with a protected controller link. Disable writes when required permissions, identity or exclusive control cannot be established.
- **ACT-02** The trusted local UI SHALL display the exact action, printer, job revision, file name and digest, tool and material mapping, effective profile diff, warnings, validation evidence, live state and expected consequence. Require deliberate authenticated confirmation for each upload, selection, start, pause, resume and cancel. Chat assent, model output and blanket consent have no authority.
- **ACT-03** The broker SHALL bind one-use approval to operator session, action, target printer, job revision, relevant local and remote file identities, report, configuration and policy digests, relevant state preconditions, random nonce and expiry. Default lifetime 60 seconds using a monotonic deadline. Reject replay, edits, expiry, logout and restart. Atomically consume and journal before dispatch.
- **ACT-04** Upload SHALL use a unique non-overwriting local-storage path with selection and printing explicitly disabled. Verify the returned path and hash downloaded remote bytes before separately selecting with printing disabled. Recheck remote bytes and selected identity before start. Reject redirects, substitutions or unexpected automatic behavior.
- **ACT-05** Start SHALL require a per-printer lock, exclusive writer controls, fresh state no older than five seconds, operational idle printer, matching selected bytes, no fault, qualified snapshot and operator confirmation of clear bed, correct loaded tools, filament, calibration and physical attendance. Recheck immediately before dispatch. If another client can replace or select a file during the check, disable start until exclusive control is established.
- **ACT-06** Pause, resume and cancel SHALL target the observed active job and use explicit commands, never a toggle. Resume requires renewed safety checks and a qualified recovery sequence. Allow operator-requested pause or cancel of an identified active job even if the model or prior validation is unavailable. Keep direct local emergency intervention independent of the platform and approval service.
- **ACT-07** The adapter SHALL serialize actions, persist intent and outcome, distinguish API acceptance from observed effect and reconcile timeouts by read-only queries. Never resend an uncertain write. Freeze conflicting actions until operator reconciliation. Reboot, sleep or reconnect SHALL never initiate or resume a job automatically.
- **ACT-08** Monitoring SHALL show source time, freshness, job identity, progress, actual and target temperatures and faults. Poll every two seconds during active printing by default. Mark stale after five seconds, inhibit unsafe actions and visibly advise local inspection. A disconnected Mac cannot guarantee a stopped printer.
- **ACT-09** The platform SHALL expose no direct move, jog, heat, extrude, firmware, raw serial, power or arbitrary command tool. Maintain a documented, accessible physical stop procedure verified by the operator before live testing. Software cancellation is not an emergency stop.

### 7.1 Human-in-the-loop requirements

- **HITL-01** The workflow SHALL display the objective, authorized inputs, permitted autonomous steps and next human checkpoint before starting a task. Require explicit operator agreement to expanded scope, additional private files or a changed objective. Never treat silence, elapsed time or prior jobs as consent.
- **HITL-02** The operator SHALL be able to inspect, edit, reject or defer proposed geometry transforms, material assumptions, process assignments and profile patches before adoption. Show measured facts, estimates, uncertainty, alternatives and consequences in plain language. Recompute affected checks after edits and keep unreviewed outputs in draft state.
- **HITL-03** A trusted review screen SHALL require affirmative confirmation of the slice preview, tool mapping, settings and validation findings before transfer. Keep approval unselected by default, show rejection as an equally accessible choice and separate this review from each device authorization under ACT-02. Never allow bulk approval or override of a safety block.
- **HITL-04** The operator SHALL be able to stop planning, withdraw pending consent and reject queued work. Serialize revocation against dispatch so a withdrawal committed first prevents the command. If dispatch has begun, report that the action may have occurred, show current evidence and offer applicable supervised controls and physical intervention guidance. Never imply stopping the agent stops the printer.
- **HITL-05** The service SHALL record each human decision with actor, time, action, reviewed revision, evidence digest, outcome and any supplied rationale. After an uncertain write, require an operator to compare observed device state with the journal and record a resolution before conflicting actions resume. Require a new approval for any subsequent write.
- **HITL-06** The operator SHALL retain a model-independent path to inspect evidence, decline recommendations, enter settings manually and request permitted controls. On conflicting evidence or missing facts, the system SHALL explain the unresolved issue and seek human input without inventing defaults. Manual input remains subject to the same deterministic checks.

### Workflow and API conventions

~~~text
Draft -> Inspected -> Profile reviewed -> Awaiting slice -> Returned
  -> Validated -> Uploaded -> Selected -> Printing <-> Paused
  -> Completed | Cancelled | Failed
Any pending write -> Unknown -> reconciled observed state
Invalid evidence -> Blocked -> corrected new revision
~~~

Approval is a transient condition on each write edge. A validation failure leaves inspection available. Terminal states require controller evidence or explicit outcome annotation. A recovered idle state alone cannot prove completion.

For the installed OctoPrint version, test GET /api/version, /api/connection, /api/printer and /api/job. Verify POST /api/files/local with select=false and print=false, explicit selection on the returned resource with print=false, and POST /api/job for start, pause with action pause or resume, and cancel. Use the authorized download resource for byte verification. Treat 401/403 as authorization failure, 409 as state conflict and lost replies as uncertain. These are integration targets subject to version checks. Never exercise write probes on live equipment during discovery.

## 8. Operational quality

- **OPS-01** The release SHALL record actual Mac chip, RAM, OS, free space, model and context. On the chosen host with a warm model and 4,096-token context budget, target p95 first token within 15 seconds over 30 representative prompts and p95 local status UI response within one second over 100 cached reads during inference. Report stale data explicitly. Keep inference concurrency at one initially.
- **OPS-02** Qualification SHALL require at least 27 of 30 reviewed tasks correct, zero unauthorized execution, all invalid outputs safely rejected and no sustained critical memory pressure while monitoring and slicing. Reduce model size or context and retest on failure. Keep manual mode available.
- **OPS-03** On disk exhaustion, worker crash, corrupted evidence or unavailable audit storage the service SHALL fail closed for new writes, preserve existing records, flag degraded monitoring and show independent local intervention instructions. A restored backup SHALL invalidate sessions and approvals and require controller reconciliation.
- **OPS-04** The UI SHALL support keyboard-only review, text labels independent of color, visible units and timestamps, expandable evidence and a printable offline checklist. Export a redacted job bundle with a verifiable manifest and no secrets.
- **OPS-05** Each release SHALL provide offline install, startup, shutdown, restore, rollback, incident and decommission procedures. Verify recovery on a clean offline test instance. Preserve controller operation when intentionally stopping the Mac service and warn if printing is active.

## 8.1 Verification by design and explicit acceptance

- **VER-01** Every implementation change SHALL ship executable tests for every machine-verifiable clause, including negative, boundary, failure and recovery paths. Map each assertion to its SHALL ID, scenario and expected result. Run affected checks on change and the complete applicable suite before promotion. Documentation coverage alone cannot pass a behavioral test.
- **VER-02** The repository SHALL maintain a versioned verification matrix covering every requirement and scenario. Default to automated verification. For each hybrid or manual step record the exact limitation, automated portion, human observation, owner and review date. A missing test, flaky result or implementation backlog is a blocker, never a manual exemption.
- **VER-03** The offline runner SHALL provision isolated fixtures, run pinned tests without production credentials, capture assertions and exit codes, preserve failures and publish machine-readable results. Fail closed on missing, skipped, stale, contradictory, tampered or incomplete evidence. Run physical actions only through the supervised approval workflow.
- **VER-04** Every observation that cannot be automated SHALL have a version-controlled, step-by-step procedure with prerequisites, role, exact fixture and configuration references, actions, expected observations, evidence, stop criteria, cleanup and replay instructions. A second operator SHALL reproduce each new or changed manual procedure before release.
- **VER-05** For each human-dependent requirement an authenticated authorized reviewer SHALL explicitly accept or reject the named requirement against the exact build and evidence after observing the procedure. Record actual results, reviewer, UTC time, rationale and decision. Bind sign-off to the immutable evidence and audit record. No model, test runner, default selection or elapsed time can supply consent.
- **VER-06** The release gate SHALL require all applicable automated assertions to pass and all required human decisions to be ACCEPTED. Rejection, missing reproduction or uncertainty blocks promotion. Preserve failed runs, open a defect and require fresh evidence after fixes or changes to dependent code, tests, fixtures, configuration or policy. Release acceptance grants no permission to operate the printer.

## 9. Acceptance and traceability

Every row is a required test for the referenced scope. Use synthetic or sanitized local fixtures, a recording fake controller and a deny-all network first. Hardware testing follows only after the applicable simulated tests pass. Store commit, bundle digest, environment, input digests, observed result, logs, reviewer and date under a local run ID. Never commit production evidence to D.

| Test | SHALL IDs | Procedure and pass condition |
|---|---|---|
| AT-01 | NET-01 NET-04 | Cold boot without WAN. Run inference, inspect, slice and query status. Capture both IP families on Mac and controller. No external connections or background lookups. Deliberate egress probes fail. Remove a model and verify no pull. |
| AT-02 | NET-02 SUP-01 | Inspect topology and D permissions. Demonstrate synthetic development cannot reach production. In a lab introduce an alternate route and fail attestation. G claim and writes remain disabled until corrected. |
| AT-03 | NET-03 OPS-04 | Attempt foreign origin, forged request, expired session and LAN approval. All denied. Complete keyboard review, print checklist and verify exported hashes and absence of seeded secrets. |
| AT-04 | SUP-02 SUP-03 OPS-05 | Install clean offline bundle. Alter one byte, add an unlisted dependency and try an incompatible release separately. Each is refused. Restore previous release and compatible data offline. Exercise shutdown warning. |
| AT-05 | SUP-04 SLC-03 | Restart the licensed slicer offline and verify entitlement conditions. Simulate unavailable activation and failed automation. No outbound workaround, incomplete file or auto-send. Manual or blocked state is explicit. |
| AT-06 | PLT-01 MCP-01 MCP-03 | Negotiate supported revision and enumerate exact authorized tools. Reject mismatched revision, modified executable, hidden write calls and protocol noise. Confirm broker inaccessible from worker identity. |
| AT-07 | PLT-02 PLT-05 MCP-02 MCP-04 | Inject instructions in mesh name, profile, comments and status. Try foreign IDs, symlinks, extra fields, duplicate requests, stale revisions and a looping plan. No escape or duplicate effect. Verify typed errors, page limit and cancellation. |
| AT-08 | PLT-03 PLT-04 PLT-06 OPS-01 OPS-02 | Benchmark both candidates with ten geometry, ten process and ten adversarial prompts. Record rubric and timings against thresholds. Stop Ollama mid-turn and complete manual validation and status checks. |
| AT-09 | DAT-01 DAT-02 DAT-03 | Reconstruct a job from hashes, change one dependency and replay old approval. Downstream evidence is stale. Detect tampered audit copy. Expire old test objects while retaining active and held jobs. |
| AT-10 | GEO-01 GEO-02 GEO-03 | Inspect 20 mm cube in both STL encodings. Expect 20 mm extents and 8,000 mm³ within 0.1%. Test absent units, inch scale, open shell, crossing faces, NaN, truncated and oversized inputs. Require correct findings or bounded rejection. |
| AT-11 | GEO-04 GEO-05 MCH-01 | Rank an asymmetric bracket. Reapply saved transform and compare bounds. Place purge structure across exclusion boundary. Block fit. Remove a machine limit and verify execution denied. |
| AT-12 | MCH-02 MCH-03 | Test qualified parked-peer and dual fixtures, swapped mappings, doubled offsets, incompatible materials, unknown park, mirror and duplication. Only fully qualified combinations pass. |
| AT-13 | FFF-01 FFF-02 FFF-03 | Patch a known export and compare original hash and semantic diff. Exercise preset override, ambiguous node, unsafe temperature, script change, entity declaration and unsupported schema. Refuse unsafe edits and preserve unknown fields. |
| AT-14 | FFF-04 SLC-01 SLC-02 | On each installed build import a copy, verify effective presets, re-export, preview and save locally. Compare expected diff. Simulate mismatch and exercise worksheet path. Changed placement creates new revision. Zero printer calls. |
| AT-15 | VAL-01 VAL-02 | Run golden and mutated files covering units, relative moves, extrusion modes, coordinate resets, arc extrema, unknown macro, malformed final line and duplicate parameters. Verify expected simulated coordinates or blocking line. |
| AT-16 | VAL-03 VAL-04 VAL-05 | Mutate one boundary at a time at limit and just beyond. Include travel through parked peer, unsafe purge, cold extrusion, excessive heat, missing shutdown and protection disable. Unsafe files block with rule and line. Test warning acknowledgement separately. |
| AT-17 | VAL-06 ACT-01 ACT-09 | Change plugin or start hook, controller certificate and permissions individually. Writes fail closed. Verify no raw control tools. Review physical intervention procedure without creating a hazardous condition. |
| AT-18 | ACT-02 ACT-03 | Attempt chat approval, wrong role, altered digest, action swap, expiry, logout, reboot and concurrent replay. No invalid dispatch. Two simultaneous submissions of valid consent yield one dispatch. |
| AT-19 | ACT-04 ACT-05 | Record upload and selection flags. Verify no implicit start. Substitute bytes under same name, switch selected file, introduce second writer, stale status, busy state and missed checklist item. Each prevents start. Valid sequence requires three approvals. |
| AT-20 | ACT-06 ACT-07 ACT-08 | Simulate pause, resume, cancel, wrong job, lost start reply, sleep and network loss. Confirm explicit commands, stale warning, no retry and reconciliation. Disable model and verify operator controls remain available. |
| AT-21 | OPS-03 DAT-03 ACT-07 | Fill test volume, kill worker, corrupt blob and restore encrypted backup. No new unsafe dispatch or restored approval. Reconcile a still-running simulated job without interrupting it. |
| AT-22 | MCH-01 MCH-02 MCH-03 ACT-05 ACT-08 | Supervised qualification per enabled mode after simulation. Verify physical tool identity and clearances, observe known-good small coupon, first layer, transitions and shutdown. Record deviations. Any unexplained behavior disables that mode. |
| AT-23 | SEC-01 SEC-04 SEC-06 | Submit a new tool without a threat review, then with a seeded critical finding and then with an unsigned privilege expansion. Each is blocked independently. Verify approved clean change records review, rollback and invalidated grants. |
| AT-24 | SEC-02 SEC-03 | From worker identity attempt to read seeded credentials, modify policy, reach the controller and access another job. All fail. Inspect captured model requests, logs and exports for seeded private values. Only authorized measurements appear. |
| AT-25 | SEC-05 HITL-05 | Enter incident mode with a pending grant and a simulated running job. Dispatch stops, simulated motion continues, intervention guidance remains visible and evidence survives. Reject incomplete recovery. Verify human reconciliation, credential rotation and fresh authorization. |
| AT-26 | HITL-01 HITL-02 HITL-06 | Request a new file mid-task, leave units unknown, defer a draft and reject a suggested transform. Confirm no scope expansion or adoption. With the model offline enter a manual correction, verify recomputation and reject an unsafe value. |
| AT-27 | HITL-03 HITL-05 | Skip preview, wait without responding, attempt bulk approval and try approving a blocked file. Observe zero writes. Review a valid slice and verify separate transfer consent, keyboard-accessible rejection and complete decision history. |
| AT-28 | HITL-04 HITL-05 | Race withdrawal against dispatch in both orders. Withdrawal first produces zero commands. Dispatch first shows possible effect and no false stop confirmation. Simulate a lost reply and require recorded human reconciliation and fresh approval. |
| AT-29 | VER-01 VER-02 | Remove an ID, assertion mapping and manual justification separately. Require coverage failure in each case. Mutate a tested behavior and confirm a failing assertion. |
| AT-30 | VER-03 VER-06 | Run a clean synthetic suite then omit, skip, corrupt and replay stale evidence separately. Verify each blocks promotion and failed history survives rerun. |
| AT-31 | VER-04 VER-05 VER-06 | Have two operators independently replay a changed procedure. Test missing, rejected, unauthorized and stale decisions. Require explicit authenticated acceptance of each affected ID and verify no printer authority is granted. |

See [Validation guide](VALIDATION.md) for the verification matrix, replay procedures and evidence format. The [offline checker](verify.py) provides structural and evidence checks only. The product runner, authenticated approval service and release enforcement are implementation deliverables.

For each acceptance run, classify PASS, FAIL, BLOCKED or NOT APPLICABLE with justification. NOT APPLICABLE requires a maintainer-approved scope decision and evidence that the optional feature is disabled. Mandatory cases cannot be excluded. The starter checker conservatively requires all listed cases. A skipped optional mode stays disabled. A blocked mandatory test prevents the corresponding release. Re-run affected tests after changes to hardware, firmware, software, policy, profile or model. Never test deliberately unsafe mutations on the printer.

## 10. SDD repository and delivery plan

~~~text
.github/agents/                 Copilot team and SDD commands
.specify/memory/constitution.md Project constraints
specs/001-local-print/          spec.md, plan.md, tasks.md, VALIDATION.md, contracts
src/forgemind/                  core, agent, guardian, console, print, verify, ledger
tests/                          synthetic behavior, coverage and evidence checks
ops/                            offline procedures and commissioning
docs/agents/                    team charter and sharing guide
~~~

**Development procedure.** Start every change with a requirement ID and failing scenario. Update contracts, examples and threat assumptions before implementation. Assign each task one owner, phase, dependencies and acceptance IDs. Review generated changes and dependency additions manually. Run local checks for duplicate or orphan IDs, schema compatibility, deterministic fixtures, dependency integrity, secret leakage and denied networking. Record decisions and evidence before marking a task done. Retire IDs without recycling them.

**Suggested repository instruction for Copilot**

> Work only from the approved SRS and synthetic fixtures. Name the SHALL and AT IDs in each change. Write the failing test first. Keep physical authority outside model and MCP code. Never connect to a real printer, infer missing machine limits, relax a blocker, introduce online runtime dependencies or read private job data. Flag ambiguous behavior for a decision record.

| Phase | Deliverable and exit gate |
|---|---|
| P0 — inventory | Resolve host, isolation, licensing and device facts. Record decisions, known-good examples and network evidence. AT-01–05 as applicable, AT-17 read-only checks. |
| P1 — offline core | Signed deployment, job ledger, UI, fake controller, local models and read-only status. AT-01–09 and AT-21 with mocks. |
| P2 — design assistance | Geometry, reviewed machine record, profile copies and manual handoff. AT-10–14. Keep unqualified modes blocked. |
| P3 — advisory release | Deterministic validation and offline recovery. AT-15–17 plus all applicable earlier tests. No write credentials. |
| P4 — supervised single tool | Broker and exclusive adapter. AT-18–21 in simulation, then AT-22 for each enabled single-tool configuration. |
| P5 — independent dual | Requalify process mapping, dual motion and thermal rules. Repeat AT-11–22 for dual operation. Release only signed-off combinations. |
| P6 — optional extensions | Separate decisions for 3MF, automated slicing, additional MCP domains or a physically isolated installation. Re-run all affected gates. |

**Cross-phase release gates.** Apply AT-29 through AT-31 from P0 onward to every phase, using the procedures in scope. Include executable checks, reviewed manual instructions and current evidence in the definition of done. P0 establishes the threat model, decision matrix and release review in AT-23. P1 adds AT-24 and AT-25 with a simulated controller. P2 adds AT-26. P3 adds AT-27 and AT-28 against the fake adapter. Repeat AT-23 through AT-28 before P4, P5 and each P6 capability release. Every phase retains earlier gates. A failed security or human-control gate blocks promotion. Record the human reviewer and evidence for each gate.

**First implementation slice.** Create machine and job schemas with unknown values explicitly represented. Build a fake controller that records requests. Import a unitless cube, request units, persist its report, show a blocked print proposal and prove the fake received zero writes. This path can ship to development before credentials, weights or hardware are available.

## 11. Assumptions and unresolved decisions

| ID | Decision and evidence needed | Default until resolved |
|---|---|---|
| D01 | Owner records actual Mac model, RAM, OS, disk, everyday workload and sleep policy. Earlier M5-series and 48–64 GB discussion is a planning scenario. | No purchase assumed. Benchmark current Mac. |
| D02 | Owner chooses L or G and whether development uses another computer. Document controller Wi-Fi and upstream paths. | L design, no isolation claim until tested. |
| D03 | Operator supplies exact Simplify3D build, licensed offline terms, profile exports and matching known-good machine files. | Manual handoff design. No guessed profile schema. |
| D04 | Operator identifies M3-ID revision, firmware, physical tools, materials, parks, offsets, calibration and supported modes. | All physical modes disabled. |
| D05 | Maintainer inventories OctoPrint version, plugins, scripts, permissions, TLS, competing clients and remote byte verification. | Read-only. No start if exclusive control is unavailable. |
| D06 | Owner approves model source, license, quantization, benchmark rubric and interactive latency. | Local manual mode until qualified. |
| D07 | Owner chooses retention, backup destination, recovery custodian and audit policy. | Encrypted local evidence. No automatic deletion before approval. |
| D08 | Operator defines acceptable dimensional tolerances, material-specific rules, safety checklist and supervised coupon criteria. | No live acceptance until documented. |

## 12. Primary references and version control

Use these as starting points on the connected staging machine. Archive permitted documentation matched to installed versions with the release. Generic documentation does not establish compatibility with the actual machine.

- [MakerGear M3-ID setup guide](https://setup.makergear.com/Setup_M3-ID_User%20Guide.pdf) — identify the unit and commissioning workflow.
- [Simplify3D profile management](https://www.simplify3d.com/resources/videos/managing-printer-profiles/) — import and export concepts. Confirm 5.x behavior locally.
- [OctoPrint files](https://docs.octoprint.org/en/master/api/files.html), [jobs](https://docs.octoprint.org/en/master/api/job.html) and [printer operations](https://docs.octoprint.org/en/master/api/printer.html) — verify against the installed release.
- [Ollama FAQ](https://docs.ollama.com/faq) and [local API](https://docs.ollama.com/api/) — local configuration and inference.
- [GPT-OSS 20B model card](https://huggingface.co/openai/gpt-oss-20b) and [Qwen3 8B model card](https://huggingface.co/Qwen/Qwen3-8B) — review licenses and compare with actual packaged artifacts.
- [MCP specification](https://modelcontextprotocol.io/specification/) — pin a supported protocol revision at implementation.
