# ADR 0002 · Accepted
**M0 "Ask before you print" · development demonstration, no promotion**

Status: Accepted by the owner on 2026-12-26 as a development decision. The owner approved decisions 1–5 in session and then told Compass in session to set this status. Compass recorded the change and did not decide it. This is not a VER-05 acceptance of any requirement, it promotes nothing, and no `ACCEPTED` value belongs in a results file.

## Context
- The spec places the first useful release at P3 (reviewed G-code with read-only status). That needs the machine facts in D03–D05 and most of AT-10–28, so it is not a small first step.
- Spec §10 allows the first slice to ship "before credentials, weights or hardware". The plan said "After inventory". Decision 2 resolves the disagreement.
- The owner wants to see AI-assisted preparation working locally now, with no printer in the loop.

## Decision
1. **Approval.** The owner approved M0 as a development demonstration with no promotion. M0 produces no release evidence and records no requirement acceptance.
2. **Preconditions.** Only SUP-01 development separation and the slice threat model (M0-02) precede implementation. The P0 inventory (D01–D05) stays on the path to P1 and later phases.
3. **Live model.** M0 uses `gpt-oss:20b` through local Ollama. The owner supplied the install facts recorded under "Owner inputs". A scripted stand-in model drives all automated tests. The live model is an unqualified candidate until the PLT-04 comparison with a Qwen3 candidate (T08), and the interface says so.
4. **Interfaces.** A terminal Console and a loopback Web Console both ship in M0. Both are thin front ends over one service layer. Neither may offer a capability the other lacks. Web controls follow NET-03: loopback bind, Host and Origin allowlist, local login, CSRF protection, 15-minute idle expiry. LAN viewing stays off. A standalone HTML user manual with step-by-step instructions is a deliverable (M0-17).
5. **STL export.** STL export with a checksum manifest is in scope as the manual handoff (a subset of SLC-01). It never overwrites a file, never transfers anything, and has no file watcher.
6. **Visual documentation.** Standalone `docs/overview.html` and `docs/architecture.html` are deliverables (M0-16). Every factual statement carries one of four evidence labels, defined below.

## Out of scope
Slicer profiles, real machine values, G-code validation, OctoPrint, any approval or dispatch path, LAN viewing, the stdio MCP transport, model comparison, signed install bundles.

## Dependency record
No new Python packages. The Web Console uses the standard library only. Ollama and the `gpt-oss:20b` weights are external runtime items provisioned by the owner outside this repository. ForgeMind neither vendors nor downloads them. Password hashing is a proposal (`hashlib.pbkdf2_hmac`) until spike M0-S3 reports.

## Documentation evidence labels
- **VERIFIED**: checked against a cited repository artifact. The row names the method, `read` or `run`. Nothing is `run` unless its output is archived.
- **CONFIRMED**: stated by the named owner and recorded in a decision in this repository.
- **INFERRED**: deduced from cited VERIFIED or CONFIRMED statements.
- **ASSUMED**: not yet validated. The row names the verification step.

## Consequences
- `verify.py check` still requires all 31 scenarios, so M0 uses `lint` only, as VALIDATION.md already says for partial milestones. M0 results cannot go in a results file.
- Decisions made through either interface are labeled DEV. They are not VER-05 acceptances.
- The Guardian prototype in `src/forgemind/guardian/policy.py` takes a caller-supplied clock. ACT-03 requires a monotonic deadline. M0 has no dispatch path, so M0 does not rely on that prototype for authorization.
- The manual-handoff export (decision 5) must pass a re-inspection round trip, so the export cannot silently alter geometry.

## Owner inputs
Label **CONFIRMED**: the owner supplied the original inputs in session on 2026-12-26 and the full digest and host versions on 2026-12-28. The original values for M0-D1 are transcribed from the owner's terminal capture of `ollama show gpt-oss:20b` and `ollama list`. The image is not stored in this repository. These inputs have not been independently verified.

| ID | Status | Recorded value or default |
|---|---|---|
| M0-D1 | Resolved | Model `gpt-oss:20b`. Architecture `gpt-oss`, 20.9B parameters, quantization MXFP4, context length 131072, embedding length 2880, template source `harmony`, `requires 0.30.0`, license Apache License 2.0 (Version 2.0, January 2004). Capabilities: completion, tools, thinking (levels low, medium, high; default medium). Model default parameter: temperature 1. `ollama list` shows ID `f38aa0c53da5` (the 12-character short ID), size 13 GB, modified 25 minutes before the capture. Owner-supplied full digest: `f38aa0c53da5f8c49d08c43a99df24ff53167fe68e24664a7777288e7656fdfe`. |
| M0-D2 | Resolved for M0 | The capture shows host name `Leos-Mac-mini`. The owner reported Apple M4 Pro, 68,719,476,736 bytes (64 GiB) RAM, macOS 27.3, Ollama 0.40.26 and Python 3.9.6. Other D01 inventory, including disk space, workload and sleep policy, remains open. These versions have not been checked against current stable releases. |
| M0-D3 | Resolved | Web login secret lives outside the repository in an owner-only file, not in the repository and not in an environment variable. Compass proposes the default path `~/Library/Application Support/ForgeMind/web-login.json` on the internal home volume, because `/Volumes/dev` may be a volume that ignores file modes. The owner can change the path. The file holds only a salted password hash and its KDF parameters, never the password. The Web Console refuses to start unless the file exists, belongs to the current user and has mode 0600, and its parent directory has mode 0700. The secret is never printed or logged. The manual and runbook document creation, rotation and removal. Keychain is a later option, not M0. |
| M0-D4 | Resolved | Export directory `/Volumes/dev/development/3DPrint/export`, outside the repository. The glob check made this session did not find that directory, so the owner creates it once as the runbook says. ForgeMind never creates parent directories, never writes elsewhere and refuses any resolved path outside it. SUP-01 note (INFERRED from the folder name, not inspected): the parent `3DPrint` may hold real designs. M0 reads nothing there, automated tests use temporary directories only, every manifest labels its files DEV and synthetic, and M0-15 checks this path against SUP-01. |

Other models listed by the owner (`gemma4:12b`, `gemma4:26b`, `llama2:latest`) are not part of M0 and are not selected.

On 2026-12-28 the owner confirmed SUP-01 development separation and reported
checking the four [startup controls](../tasks.md) outside Copilot for that
session. This is not an independent host attestation or AT-02 replay.

## M0 exit criteria
All must hold. None is an acceptance.
1. `python3 tools/check.py` passes with M0 tests added and no test weakened.
2. A scripted scenario run through the terminal Console and through the Web Console writes identical ledger records.
3. Every path leaves the recording fake printer with an empty request list.
4. The owner has run the live-model smoke procedure and archived its output.
5. Sentinel has reviewed M0 and Scribe has recorded each finding with a disposition.
6. A second person has followed the user manual unaided, and the owner has recorded an AT-26 dry run.
