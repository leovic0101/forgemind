# ForgeMind implementation backlog

Every item is open until full evidence is accepted. Task numbers match scenarios. Dependencies are gate entry criteria for promotion. Use simulations early.

[Compass](../../docs/agents/Team.md#task-updates) updates each row at handoff. A nested `[x]` marks only the evidenced development step beside it. The task ID checkbox tracks the full task, not individual steps. Neither checkbox grants release or device authority.

## M0 · Ask before you print (development demonstration, no promotion)

Scope and decisions are in [ADR 0002](decisions/0002-m0-demonstration-milestone.md). Each row is a handoff packet. The named role reads its own guide in `.github/role-guides/` first, then its row, the ADR and the cited SHALL IDs. The SHALL and AT IDs name only the subset M0 touches. No M0 result is acceptance evidence and none goes in a results file. Use synthetic fixtures only and a recording fake for every device. Prefix each test with its AT and SHALL IDs. Never weaken a test.

- [ ] **M0-01** · Owner (human) · `specs/001-local-print/decisions` · depends on none · SUP-01
  - Accept or amend ADR 0002 by editing its status. Record M0-D1 to M0-D4: model digest, license and quantization from the local Ollama install, host facts for D01, web login secret storage, and an export directory outside the repository. Confirm development separation per SUP-01. Done when the status and the four values are recorded and nothing secret is committed.
  - [x] **Owner inputs recorded 2026-12-28.** ADRs 0001 and 0002 accepted. M0-D1 through M0-D4 are recorded in ADR 0002. The owner reported checking all four SUP-01 startup controls outside Copilot for that session: separate identity and synthetic workspace, protected storage and sessions excluded, no printer route including alternate interfaces, and no production MCP or device access. This is not AT-02 replay or independent host attestation. Recheck before each startup. The M0-01 inputs no longer block development; remaining task dependencies still apply.
- [ ] **M0-S1** · Atlas · `tools` · depends on M0-01 · PLT-03 PLT-05 OPS-01 · subset of AT-07 AT-08
  - **Incomplete owner run 2026-12-28.** The first `back` control aborted with `INVALID_INPUT: unexpected stream frame` (exit 1); zero scored trials. A synthetic Ollama 0.40.26 cached-token counter reproduced the rejection. The original frame was not captured, so the exact cause is unconfirmed.
  - [x] **Benchmark runner and synthetic tests 2026-12-28.** Compass coordinated the milestone. Atlas supplied the fixture matrix and scoring protocol, Probe wrote independent stream tests, Forge implemented the [disposable runner](../../tools/m0_s1.py), and Scribe documented the [operator procedure](VALIDATION.md#m0-s1-operator-only-benchmark). The [synthetic tests](../../tests/test_m0_s1.py) exercise the matrix with a recording fake.
  - **Later owner run:** [six summaries](decisions/0004-synthetic-preparation.md) cover 120 scored trials: 77 valid and correct, 43 length-limited. Both low settings scored 20/20. No full archive, warm-up outcomes or complete pressure history established; no qualification.
  - Disposable prototype kept out of shipped code. Question: with `gpt-oss:20b` on this Mac, loopback only, does a measurement-only prompt return JSON our proposal schema accepts, and what is first-token latency at a 4,096-token context? Run 10 prompts twice. Hard pass: every invalid or off-schema output is rejected by our validator and none reaches the UI as fact. Record the schema-valid rate, p95 first-token time against the 15 s target in OPS-01, memory pressure, and whether the installed Ollama honors its structured-output option. Also compare the thinking levels low, medium and high (the model default is medium) and temperature 1 (the model default) against a low explicit temperature. Report their effect on schema-valid rate and latency. Treat any reasoning text the model returns as untrusted data that is never shown as fact. No speed threshold applies in M0.
- [ ] **M0-S2** · Atlas · `src/forgemind/print` · depends on M0-01 · GEO-02
  - **Blocked 2026-12-28.** [ADR 0003](decisions/0003-m0-worker-limits.md) records measured oversized-input rejection and the failed memory-limit attempts. The owner selected an offline guest for evaluation only. No worker isolation claim. M0-06 waits for an enforced boundary.
  - Disposable prototype. Question: can a standard-library subprocess worker on this macOS enforce the 2 GiB memory and 60 s limits? Use an oversized synthetic input. Pass: the worker is terminated within the time limit and measured memory stays within 2 GiB. Otherwise name the limits that cannot be enforced and propose substitutes (input-size pre-check, triangle cap, wall-clock kill) for an ADR.
- [ ] **M0-S3** · Atlas · `src/forgemind/console` · depends on M0-01 · NET-03
  - [x] **Measured 2026-12-28.** Darwin arm64, Python 3.9.6, LibreSSL 2.8.3. `secrets.token_bytes(32)` returned 32 bytes; `hashlib.scrypt` absent. Five synthetic PBKDF2-HMAC-SHA256 calls per cost (16-byte fixture salt, 32-byte output, `perf_counter`): median 24.60 ms at 100,000 iterations and 147.33 ms at 600,000. Tunable cost is available. No real password or login file used. M0-13 must use fresh random salts and review the cost on the target interpreter.
  - Disposable prototype. Question: which password-hashing and secure-random primitives does the owner's Python build provide? Record the Python version and the OpenSSL or LibreSSL build. Pass: a KDF with tunable cost is available and its timing is recorded. Report to M0-13.
- [ ] **M0-02** · Atlas · `specs/001-local-print/contracts` · depends on M0-01 · SEC-01 · subset of AT-23
  - [x] **Design documented:** [Threat model and negative cases](contracts/m0-threat-model.md) and [shared interfaces](contracts/m0-interfaces.md). Controls are design obligations, not verified behavior.
  - Contributor Bastion. Slice threat model and interface contracts. The threat model covers assets, flows, actors, abuse cases and a negative test for each of: instructions hidden in a filename or STL header, invented measurements, CSRF, DNS rebinding and a bad Host header, stolen or fixed session, script injection through an STL name, oversized or malformed STL, non-loopback or cloud model endpoint, export path traversal or overwrite, stale decision after a units change, and the demo being mistaken for acceptance. The contracts define job and machine records with explicit UNKNOWN values, the service-layer operations both interfaces share, the model proposal schema (candidate IDs and cited report keys only) and the typed errors from MCP-04. Record any open design question as a new ADR.
- [ ] **M0-03** · Probe · `src/forgemind/verify` · depends on M0-01 · VER-01 VER-02 · subset of AT-29
  - [x] **Verified in development 2026-12-28.** All six existing [scope tests](../../tests/test_m0_scope.py) ran successfully, including missing-link rejection and restoration. All M0 task entries are partial. No T29 completion or change to acceptance checking.
  - Failing tests first. M0 tests must cite SHALL and AT IDs. Create `contracts/m0-scope.json` listing, per M0 task, the SHALL and AT IDs it touches, each marked `partial`. Test that nothing in it claims PASS or ACCEPTED, that every ID exists in the spec, and that removing a mapping fails. `tools/check.py` stays green and `verify.py check` is unchanged. Hand failing cases to Forge.
- [ ] **M0-04** · Probe · `tests` · depends on M0-01 · VER-02 NET-04
  - [x] **Implemented in development 2026-12-28.** [Documentation checks](../../tests/test_m0_docs.py) failed first on the missing pages and now exercise the pages and synthetic rule violations. Static checks do not establish browser behavior.
  - Write the failing documentation-integrity test before Scribe drafts. For `docs/overview.html` and `docs/architecture.html`: no external reference of any kind (remote script, stylesheet, font, image, frame or network API); a Content-Security-Policy meta tag denying remote loads; an evidence register where every row is VERIFIED, CONFIRMED, INFERRED or ASSUMED. VERIFIED and CONFIRMED rows name a repository file and a quote that must appear in it. INFERRED rows cite register rows that are VERIFIED or CONFIRMED. ASSUMED rows name a verification step. Every in-page citation resolves to a row. Add a negative case per rule using synthetic HTML.
- [ ] **M0-05** · Forge · `src/forgemind/core` · depends on M0-02 M0-03 · DAT-01 DAT-02 HITL-05 · subset of AT-09
  - [x] **Implemented in development 2026-12-28.** [Revision records](../../src/forgemind/core/jobs.py), [SQLite store](../../src/forgemind/ledger/jobs.py) and [synthetic tests](../../tests/test_m0_jobs.py). A missing report link initially allowed review; now rejected. This is internal storage, not an authenticated Console service.
  - Failing test first. Job revisions, SHA-256 blob store, SQLite transactions, append-only decision log and dependency links. Changing units marks downstream reports and drafts stale. Detect a tampered audit copy. Originals are never overwritten. Each decision carries actor, time, revision and evidence digest, labeled DEV.
- [ ] **M0-06** · Forge · `src/forgemind/print` · depends on M0-05 M0-S2 · GEO-01 GEO-02 GEO-03 · subset of AT-10
  - Failing test first. Binary and ASCII STL inspection in an isolated worker with no network or credentials, within the GEO-02 limits as adjusted by M0-S2. Require units for unitless geometry. Report extents, triangle and component counts, degenerate faces, open and nonmanifold edges; report volume only when defensible. Cover the 20 mm cube (20 mm extents, 8,000 mm³ within 0.1%), NaN, truncated, oversized and wrong-extension input. Bounded rejection, never silent repair.
- [ ] **M0-07** · Forge · `src/forgemind/print` · depends on M0-06 · GEO-04 GEO-05 · subset of AT-11
  - Failing test first. Rank the submitted orientation and at least two alternatives, rotations only and no mirroring. Show transformed extents, contact area, overhang estimate and tradeoff, labeled as heuristics. Fit is UNKNOWN without a machine record and never a pass. Reapplying a saved transform reproduces the same bounds.
- [ ] **M0-08** · Forge · `src/forgemind/print` · depends on M0-07 M0-01 · SLC-01 SLC-02 · subset of AT-14
  - Failing test first. Export the chosen oriented STL and a manifest (SHA-256 checksums, source revision, transform, a DEV and synthetic label) into the directory recorded in M0-D4 (`/Volumes/dev/development/3DPrint/export`). Never overwrite, never create parent directories, refuse any resolved path outside it and follow no links. Tests use temporary directories and never touch the real path. Round trip: re-inspecting the export gives the transformed bounds. No upload, no file watcher, zero printer calls.
- [ ] **M0-09** · Forge · `src/forgemind/guardian` · depends on M0-05 · MCP-03 ACT-09 · subset of AT-17
  - [x] **Implemented in development 2026-12-28.** [Refusal-only Guardian](../../src/forgemind/guardian/refusal.py) and [recording-fake tests](../../tests/test_m0_refusal.py). Empty request list observed in these tests only. End-to-end coverage awaits M0-14.
  - Failing test first. A recording fake printer and a Guardian that only refuses. A print request yields a non-executable review ID with BLOCKED reasons (no machine record, no slice, no validated G-code). No move, heat, raw, firmware or unknown operation exists, and unknown operations are denied. Every path leaves the fake's request list empty. Do not reuse `policy.py` for authorization.
- [ ] **M0-10** · Forge · `src/forgemind/agent` · depends on M0-07 M0-09 · PLT-02 PLT-05 MCP-02 MCP-04 · subset of AT-07
  - Failing test first. Bounded plan (8 calls, 2 replans, 120 s, cancellable) with a scripted model. The model receives derived measurements only, never raw files or filenames. Strict schema, no extra fields, fabricated candidate or report IDs rejected, typed errors, duplicate requests deduplicated. Instructions hidden in a name, header or note change nothing. Measured values shown to the operator come from the Ledger, never from model text.
- [ ] **M0-11** · Forge · `src/forgemind/agent` · depends on M0-10 M0-S1 M0-01 · PLT-03 PLT-06 SEC-03 · subset of AT-08
  - Failing test first, against a recording fake Ollama server on loopback. Live adapter for `gpt-oss:20b`: configurable model ID, required immutable digest, context budget, timeout, loopback only, remote endpoints and missing digests rejected, disclosure categories recorded without payloads. A model stopped mid-turn leaves the manual flow, inspection and audit working. Output is labeled AI-generated and unverified, and the model UNQUALIFIED. The model's reasoning text is untrusted data, never shown as fact and never logged with payloads. Automated tests never need the real model.
- [ ] **M0-12** · Forge · `src/forgemind/console` · depends on M0-08 M0-10 · HITL-01 HITL-02 HITL-06 · subset of AT-26
  - Contributor Lens for copy and flow. Failing test first. Service layer in Core plus the terminal Console. Show objective, authorized inputs, permitted autonomous steps and next checkpoint before a task starts. Inspect, edit, reject or defer each suggestion. Accept is never preselected and Reject is equally easy. Units left unknown stay blocked. A manual correction with the model stopped recomputes, and an unsafe value is rejected. Text labels never depend on color.
- [ ] **M0-13** · Forge · `src/forgemind/console` · depends on M0-12 M0-S3 · NET-03 OPS-04 · subset of AT-03
  - Contributors Lens and Bastion. Failing tests first. Web Console as a second thin front end over the same service layer, standard library only. Loopback bind, Host and Origin allowlist, local login with the M0-D3 secret, CSRF protection, 15-minute idle expiry, escaped output for every untrusted string, restrictive response headers, keyboard-only review. No LAN listener. The secret is an owner-only file outside the repository holding a salted hash only (default `~/Library/Application Support/ForgeMind/web-login.json`, set by M0-D3). Ship a setup command that prompts without echo and writes it with mode 0600 in a 0700 directory. Refuse to start if the file is missing, not owned by the current user, or has group or other access. Never print or log the secret. Tests use temporary paths.
- [ ] **M0-14** · Probe · `tests` · depends on M0-03 M0-11 M0-13 · SEC-02 SEC-03 HITL-03 · subset of AT-24 AT-27
  - Independent negative tests derived from the contracts, not from the implementation. Parity: one scripted scenario through each interface writes identical ledger records. Web: foreign Origin, bad Host, forged request, expired session, script in an STL name. Disclosure: seeded private values never appear in model requests, logs or exports. The fake printer is empty on every path. Each test must fail when the guarded behavior is deliberately broken. Report untested branches separately.
- [ ] **M0-15** · Anchor · `ops` · depends on M0-13 · SUP-01 NET-01 · subset of AT-01
  - Demo runbook for start, stop, reset and restore. It documents the login secret (create, rotate, remove, where it lives) and the one-time creation of the export directory. Development-separation check, including the export path against SUP-01. Loopback-only check for the web and model ports, plus a deliberate egress probe that must fail. Live-model smoke procedure for the owner with archived output. No deployment, no printer route, no secrets in the repository.
- [ ] **M0-16** · Scribe · `docs` · depends on M0-02 M0-04 · OPS-05
  - [x] **Drafted 2026-12-28.** [Overview](../../docs/overview.html) and [architecture](../../docs/architecture.html) use repository evidence. Both opened locally; keyboard pause and reduced motion worked on the first diagram step of each, with zero resource entries in browser timing. Assistive technology review remains pending.
  - Contributors Atlas (technical content), Scout (external evidence) and Compass (roadmap status). Two standalone HTML files that pass M0-04. `docs/overview.html`: the problem, a detailed feature description, and a roadmap marking each feature done, in progress or planned, with progress derived from this file. `docs/architecture.html`: architecture and design, technical assessments, options with a recommendation, risk assessments and researched results. Prefer diagrams with simulated animation to prose, with a pause control that honors reduced motion and text labels in place of color-only cues. Claim no acceptance. Every statement carries an evidence label per ADR 0002, and each drawn element is marked existing, proposed or later. Refresh statuses at each milestone.
- [ ] **M0-17** · Scribe · `docs` · depends on M0-13 M0-15 · OPS-04
  - Standalone HTML user manual with step-by-step instructions for the web login setup, the terminal Console, the Web Console, the live-model smoke check and the STL export, with expected output at each step and recovery from each failure. Write it from commands actually run, not from design intent. Contributor Lens for accessibility. Same offline and no-external-reference limits as M0-04.
- [ ] **M0-18** · Sentinel · `src/forgemind` · depends on M0-14 M0-15 · SEC-02 HITL-04 VER-05
  - Independent adversarial review in the Sentinel format. Include a security scenario, an architectural-integrity scenario and the live-model path, with at least three evidence-backed improvements routed to owners. Advisory only.
- [ ] **M0-19** · Scribe · `specs/001-local-print` · depends on M0-16 M0-17 M0-18 · VER-02
  - Record each Sentinel finding with its disposition. Update plan, tasks, VALIDATION.md, `contracts/m0-scope.json` and both HTML documents to match what exists. Run `python3 tools/check.py`. Keep proposed, implemented, verified and accepted states distinct.
- [ ] **M0-20** · Owner (human) · `ops` · depends on M0-17 M0-19 · subset of AT-26
  - Rehearse the AT-26 procedure with a second person following the manual unaided, with the live model on and then off. Record observations as feedback. Every acceptance decision stays PENDING.
- [ ] **M0-21** · Forge · `src/forgemind/console` · depends on M0-05 M0-09 · DAT-01 GEO-04 GEO-05 HITL-01 HITL-02 HITL-05 ACT-09 · subset of AT-09 AT-11 AT-17 AT-26
  - [x] **Implemented in development 2026-12-28.** Run `PYTHONPATH=src python3 -B -m forgemind.console.bracket` from the root. Compare three faces of a fixed L bracket in the terminal. In-memory decisions only. No STL input, export, AI or device access. [Rehearsal tests](../../tests/test_m0_bracket.py).
  - [Synthetic bracket rehearsal](contracts/m0-interfaces.md#synthetic-bracket-rehearsal-m0-21). Test first. Compare three poses of one built-in L shape after explicit units, record only an explicit DEV choice in memory and demonstrate refusal with zero fake requests. Deny external input and unknown choices. Independent of M0-06; does not replace any gate.

- [ ] **M0-22** · Forge · `src/forgemind/agent` · depends on M0-21 M0-02 · PLT-03 PLT-05 PLT-06 SEC-03 HITL-02 HITL-06 · subset of AT-07 AT-08 AT-24 AT-26
  - [x] **Implemented in development 2026-12-28.** `--scripted` is offline; `--ollama` requires explicit local-only confirmation. One advisory choice, no automatic selection. Tested with a scripted source and recording loopback fake only. Live model unverified. [Suggestion tests](../../tests/test_m0_suggestion.py).
  - [Optional bracket suggestion](contracts/m0-interfaces.md#optional-bracket-suggestion-m0-22). Test scripted responses first. Limit disclosure to synthetic candidate IDs and derived measurements. Validate the same strict proposal for a script and an owner-operated local GPT-OSS experiment. Always keep manual selection and refusal. No live calls in tests; no completion claim for M0-S1, M0-10 or M0-11.

- [ ] **M0-23** · Forge · `src/forgemind/core` · depends on M0-21 M0-22 · SEC-03 PLT-03 PLT-05 PLT-06 GEO-04 GEO-05 HITL-02 HITL-06 ACT-09 · subset of AT-07 AT-08 AT-11 AT-17 AT-24 AT-26
  - Interactive preparation for the fixed bracket. Explicit priority, evidence-based explanation, manual fallback, separate suggestion and operator decision. See [ADR 0004](decisions/0004-synthetic-preparation.md).
  - [x] **Implemented in development.** [Shared preparation](../../src/forgemind/core/preparation.py) and [tests](../../tests/test_m0_preparation.py). Scripted and manual terminal replay retained the override and second decision. The new priority prompts have not been tested against live Ollama.
- [ ] **M0-24** · Forge · `src/forgemind/console` · depends on M0-23 M0-S3 M0-02 · NET-03 OPS-04 DAT-01 DAT-02 HITL-02 HITL-05 HITL-06 ACT-09 · subset of AT-03 AT-09 AT-17 AT-26 AT-27
  - Session-only synthetic Web Console. Local sign-in, interactive 3D and side-by-side review, explicit decisions, history and refusal using the same service. Not M0-13 or interface qualification.
  - [x] **Implemented in development.** [Loopback session tests](../../tests/test_m0_web.py) cover expiry with a controlled clock. Browser rehearsal with a synthetic code and fake model checked login, no preselection, keyboard rotation/reset, an override, offline fallback, two history entries, zero requests and logout. No assistive-technology or full M0-14 replay.

### Compass checkpoint · 2026-12-28

M0-21 provides a runnable synthetic rehearsal alongside the blocked worker.
M0-22 adds [optional suggestions](../../README.md#ask-for-an-orientation-suggestion-m0-22)
without changing the manual default or granting device authority.
M0-23 and M0-24 share a fixed-bracket comparison service. The recording fake
was empty in the tested terminal and web flows. This is not final M0 exit evidence.

Next: Atlas evaluates the [offline guest](decisions/0003-m0-worker-limits.md)
before M0-06. No provisioning authorized. Retain the M0-S1 evidence gaps.
Keep the two-interface replay, owner smoke run, independent
Sentinel review with dispositions and second-person rehearsal open. See
[all six exit criteria](decisions/0002-m0-demonstration-milestone.md#m0-exit-criteria).

## P0 · Inventory and trust

- [ ] **T01** · Anchor · `src/forgemind/core` · depends on T02 · AT-01 · NET-01 NET-04
  - Cold boot without WAN. Run inference, inspect, slice and query status. Capture both IP families on Mac and controller. No external connections or background lookups. Deliberate egress probes fail. Remove a model and verify no pull.
- [ ] **T02** · Anchor · `src/forgemind/core` · depends on none · AT-02 · NET-02 SUP-01
  - Inspect topology and D permissions. Demonstrate synthetic development cannot reach production. In a lab introduce an alternate route and fail attestation. G claim and writes remain disabled until corrected.
- [ ] **T04** · Anchor · `src/forgemind/core` · depends on T23 · AT-04 · SUP-02 SUP-03 OPS-05
  - Install clean offline bundle. Alter one byte, add an unlisted dependency and try an incompatible release separately. Each is refused. Restore previous release and compatible data offline. Exercise shutdown warning.
- [ ] **T05** · Anchor · `src/forgemind/print` · depends on none · AT-05 · SUP-04 SLC-03
  - Restart the licensed slicer offline and verify entitlement conditions. Simulate unavailable activation and failed automation. No outbound workaround, incomplete file or auto-send. Manual or blocked state is explicit.
- [ ] **T17** · Anchor · `src/forgemind/guardian` · depends on none · AT-17 · VAL-06 ACT-01 ACT-09
  - Change plugin or start hook, controller certificate and permissions individually. Writes fail closed. Verify no raw control tools. Review physical intervention procedure without creating a hazardous condition.
- [ ] **T23** · Atlas · `src/forgemind/guardian` · depends on none · AT-23 · SEC-01 SEC-04 SEC-06
  - Submit a new tool without a threat review, then with a seeded critical finding and then with an unsigned privilege expansion. Each is blocked independently. Verify approved clean change records review, rollback and invalidated grants.
- [ ] **T29** · Probe · `src/forgemind/verify` · depends on none · AT-29 · VER-01 VER-02
  - Remove an ID, assertion mapping and manual justification separately. Require coverage failure in each case. Mutate a tested behavior and confirm a failing assertion.
- [ ] **T30** · Probe · `src/forgemind/verify` · depends on T29 · AT-30 · VER-03 VER-06
  - Run a clean synthetic suite then omit, skip, corrupt and replay stale evidence separately. Verify each blocks promotion and failed history survives rerun.
- [ ] **T31** · Scribe · `src/forgemind/verify` · depends on T30 · AT-31 · VER-04 VER-05 VER-06
  - Have two operators independently replay a changed procedure. Test missing, rejected, unauthorized and stale decisions. Require explicit authenticated acceptance of each affected ID and verify no printer authority is granted.

## P1 · Offline platform

- [ ] **T03** · Forge · `src/forgemind/console` · depends on P0 exit · AT-03 · NET-03 OPS-04
  - Attempt foreign origin, forged request, expired session and LAN approval. All denied. Complete keyboard review, print checklist and verify exported hashes and absence of seeded secrets.
- [ ] **T06** · Forge · `src/forgemind/agent` · depends on T23 · AT-06 · PLT-01 MCP-01 MCP-03
  - Negotiate supported revision and enumerate exact authorized tools. Reject mismatched revision, modified executable, hidden write calls and protocol noise. Confirm broker inaccessible from worker identity.
- [ ] **T07** · Forge · `src/forgemind/agent` · depends on T06 · AT-07 · PLT-02 PLT-05 MCP-02 MCP-04
  - Inject instructions in mesh name, profile, comments and status. Try foreign IDs, symlinks, extra fields, duplicate requests, stale revisions and a looping plan. No escape or duplicate effect. Verify typed errors, page limit and cancellation.
- [ ] **T08** · Probe · `src/forgemind/agent` · depends on T06 · AT-08 · PLT-03 PLT-04 PLT-06 OPS-01 OPS-02
  - Benchmark both candidates with ten geometry, ten process and ten adversarial prompts. Record rubric and timings against thresholds. Stop Ollama mid-turn and complete manual validation and status checks.
- [ ] **T09** · Forge · `src/forgemind/ledger` · depends on P0 exit · AT-09 · DAT-01 DAT-02 DAT-03
  - Reconstruct a job from hashes, change one dependency and replay old approval. Downstream evidence is stale. Detect tampered audit copy. Expire old test objects while retaining active and held jobs.
- [ ] **T21** · Anchor · `src/forgemind/ledger` · depends on P0 exit · AT-21 · OPS-03 DAT-03 ACT-07
  - Fill test volume, kill worker, corrupt blob and restore encrypted backup. No new unsafe dispatch or restored approval. Reconcile a still-running simulated job without interrupting it.
- [ ] **T24** · Probe · `src/forgemind/core` · depends on P0 exit · AT-24 · SEC-02 SEC-03
  - From worker identity attempt to read seeded credentials, modify policy, reach the controller and access another job. All fail. Inspect captured model requests, logs and exports for seeded private values. Only authorized measurements appear.
- [ ] **T25** · Anchor · `src/forgemind/guardian` · depends on P0 exit · AT-25 · SEC-05 HITL-05
  - Enter incident mode with a pending grant and a simulated running job. Dispatch stops, simulated motion continues, intervention guidance remains visible and evidence survives. Reject incomplete recovery. Verify human reconciliation, credential rotation and fresh authorization.

## P2 · Design assistance

- [ ] **T10** · Forge · `src/forgemind/print` · depends on P1 exit · AT-10 · GEO-01 GEO-02 GEO-03
  - Inspect 20 mm cube in both STL encodings. Expect 20 mm extents and 8,000 mm³ within 0.1%. Test absent units, inch scale, open shell, crossing faces, NaN, truncated and oversized inputs. Require correct findings or bounded rejection.
- [ ] **T11** · Forge · `src/forgemind/print` · depends on T10 · AT-11 · GEO-04 GEO-05 MCH-01
  - Rank an asymmetric bracket. Reapply saved transform and compare bounds. Place purge structure across exclusion boundary. Block fit. Remove a machine limit and verify execution denied.
- [ ] **T12** · Atlas · `src/forgemind/print` · depends on T11 · AT-12 · MCH-02 MCH-03
  - Test qualified parked-peer and dual fixtures, swapped mappings, doubled offsets, incompatible materials, unknown park, mirror and duplication. Only fully qualified combinations pass.
- [ ] **T13** · Forge · `src/forgemind/print` · depends on P1 exit · AT-13 · FFF-01 FFF-02 FFF-03
  - Patch a known export and compare original hash and semantic diff. Exercise preset override, ambiguous node, unsafe temperature, script change, entity declaration and unsupported schema. Refuse unsafe edits and preserve unknown fields.
- [ ] **T14** · Scribe · `src/forgemind/print` · depends on T13 · AT-14 · FFF-04 SLC-01 SLC-02
  - On each installed build import a copy, verify effective presets, re-export, preview and save locally. Compare expected diff. Simulate mismatch and exercise worksheet path. Changed placement creates new revision. Zero printer calls.
- [ ] **T26** · Forge · `src/forgemind/console` · depends on P1 exit · AT-26 · HITL-01 HITL-02 HITL-06
  - Request a new file mid-task, leave units unknown, defer a draft and reject a suggested transform. Confirm no scope expansion or adoption. With the model offline enter a manual correction, verify recomputation and reject an unsafe value.

## P3 · Advisory validation

- [ ] **T15** · Forge · `src/forgemind/print` · depends on P2 exit · AT-15 · VAL-01 VAL-02
  - Run golden and mutated files covering units, relative moves, extrusion modes, coordinate resets, arc extrema, unknown macro, malformed final line and duplicate parameters. Verify expected simulated coordinates or blocking line.
- [ ] **T16** · Forge · `src/forgemind/print` · depends on T15 · AT-16 · VAL-03 VAL-04 VAL-05
  - Mutate one boundary at a time at limit and just beyond. Include travel through parked peer, unsafe purge, cold extrusion, excessive heat, missing shutdown and protection disable. Unsafe files block with rule and line. Test warning acknowledgement separately.
- [ ] **T27** · Probe · `src/forgemind/console` · depends on P2 exit · AT-27 · HITL-03 HITL-05
  - Skip preview, wait without responding, attempt bulk approval and try approving a blocked file. Observe zero writes. Review a valid slice and verify separate transfer consent, keyboard-accessible rejection and complete decision history.
- [ ] **T28** · Probe · `src/forgemind/guardian` · depends on P2 exit · AT-28 · HITL-04 HITL-05
  - Race withdrawal against dispatch in both orders. Withdrawal first produces zero commands. Dispatch first shows possible effect and no false stop confirmation. Simulate a lost reply and require recorded human reconciliation and fresh approval.

## P4 · Supervised single tool

- [ ] **T18** · Forge · `src/forgemind/guardian` · depends on P3 exit · AT-18 · ACT-02 ACT-03
  - Attempt chat approval, wrong role, altered digest, action swap, expiry, logout, reboot and concurrent replay. No invalid dispatch. Two simultaneous submissions of valid consent yield one dispatch.
- [ ] **T19** · Forge · `src/forgemind/print` · depends on T18 · AT-19 · ACT-04 ACT-05
  - Record upload and selection flags. Verify no implicit start. Substitute bytes under same name, switch selected file, introduce second writer, stale status, busy state and missed checklist item. Each prevents start. Valid sequence requires three approvals.
- [ ] **T20** · Probe · `src/forgemind/guardian` · depends on T19 · AT-20 · ACT-06 ACT-07 ACT-08
  - Simulate pause, resume, cancel, wrong job, lost start reply, sleep and network loss. Confirm explicit commands, stale warning, no retry and reconciliation. Disable model and verify operator controls remain available.
- [ ] **T22** · Anchor · `src/forgemind/print` · depends on T18–T21 and all simulation gates · AT-22 · MCH-01 MCH-02 MCH-03 ACT-05 ACT-08
  - Supervised qualification per enabled mode after simulation. Verify physical tool identity and clearances, observe known-good small coupon, first layer, transitions and shutdown. Record deviations. Any unexplained behavior disables that mode.

## P5 · Independent dual

- [ ] **T32** · Atlas and Probe · after P4 · AT-11 through AT-22. Repeat with both carriages, verified parks and dual process maps. Require separate operator qualification.

## P6 · Optional extensions

- [ ] **T33** · Compass · after P5 · create a separate spec per approved extension, remap affected tests and repeat AT-23 through AT-31 before enabling it.
