# M0-02: shared development contracts

SEC-01, partial AT-23. Design, not an implemented API. See the
[threat model](m0-threat-model.md) for owners and negative cases. Names below
describe logical operations, not a public MCP server or a dispatch interface.

## Records

- All identifiers are opaque and scoped to a job. The service derives the
  operator from trusted session context; caller data cannot supply identity,
  capabilities, a storage path, a clock or an acceptance status.
- A job revision contains job ID, positive revision (starting at 1), actor,
  UTC timestamp, objective, immutable original SHA-256 and units (`UNKNOWN`,
  `mm` or `in`). `UNKNOWN` withholds dimensional results. Inches scale by
  exactly 25.4 mm. A units decision creates a new revision; no implicit units.
- The M0 machine record has identity, configuration revision, tool mapping,
  envelope, clearance and limits all `UNKNOWN`. Fit stays `UNKNOWN`. No API
  accepts a machine override. Material, profile, slicer, G-code, validation,
  approval, remote identity and physical outcome are `UNKNOWN`, never defaults.
- ForgeMind Ledger stores immutable original and derived bytes by SHA-256.
  A report links the exact source revision and digest; a draft links its
  report in that revision. A units change makes both stale in the same SQLite
  transaction. Retain historical bytes and links. Reject stale or foreign
  references even when the bytes or units match again.
- Append-only DEV decisions contain actor, UTC time, action, reviewed job
  and revision, evidence SHA-256, outcome, supplied rationale and previous
  event digest. A units decision cites the original; an orientation decision
  cites the draft. Verify an audit copy in order against the original chain
  head, including deletion of a suffix. This is not independent secure storage.

## ForgeMind Core service shared by both ForgeMind Console interfaces

Each call binds request ID, job ID and expected revision (0 at creation).
Check session scope before lookup. Deduplicate local mutations by request ID
and input digest in scope; conflicting reuse is INVALID_INPUT, not a second
effect. Check live revision and linked evidence inside each mutation.

| Operation | Authorized input | Result or stop |
|---|---|---|
| Begin | Confirmed objective, permitted synthetic input, steps and checkpoint | New job and original reference. No further scope implied. |
| Set units | Explicit unit, reviewed revision | New revision, stale previous outputs and DEV event. |
| Inspect | Current original and units | ForgeMind Print report ID, mm bounds, topology findings, defensible volume or UNKNOWN. Block if units missing. |
| Rank | Current report | Submitted orientation plus two distinct rotations when feasible; exact transforms, extents, contact and support heuristics, tradeoffs, fit UNKNOWN. No mirroring. |
| Suggest / cancel | Current report and candidates / active plan ID | Unverified draft or typed stop. At most eight calls, two replans and 120 seconds excluding human waits. Stop scheduling on cancellation. |
| Review | Current draft, accept/edit/reject/defer, optional rationale | Record DEV decision. Never preselect acceptance. Edits require recomputation and fresh review. Manual review works without a model. |
| Export | Current reviewed transform and source | Oriented STL and DEV synthetic manifest with both geometry hashes, revision and transform under M0-D4. Verify transformed bounds on reinspection. No upload. |
| Propose print | Current job revision | Non-executable review ID and BLOCKED: no machine record, no slice, no validated G-code. |
| History | Scoped job and cursor | Read-only evidence and decisions, at most 100 per page; indicate stale records. |

ForgeMind Agent receives only candidate IDs and derived report measurements
for this turn. The entire model response must be a JSON object of this form:

```json
{"candidate_id":"rotation-1","report_keys":["extents_mm","contact_mm2"]}
```

Require exactly these two keys, unique JSON fields, one offered string ID and
a nonempty list of distinct string keys present for that candidate. No prose,
new numbers, file references, actions or extra fields. Resolve measurements
from the current report, not model output. Reject invalid replies as
INVALID_INPUT; never log raw prompts, reasoning or responses. Label suggestions
AI-generated and unverified, and the live model UNQUALIFIED.

## Failure and verification

Return request ID, revision, warnings and evidence IDs with exactly one typed
result or error. MCP-04 vocabulary: INVALID_INPUT (malformed), NOT_AUTHORIZED
(scope), STALE (revision or dependency), UNSUPPORTED (unknown operation),
LIMIT (budget), OFFLINE (unavailable dependency), BLOCKED (policy or missing
fact), UNKNOWN_OUTCOME (effect uncertain; reconcile, never retry blindly).
Do not leak foreign identifiers. Never convert timeouts into success.

ForgeMind Guardian only refuses. Neither a known operation nor an unknown one
has a dispatch path. ForgeMind Verify checks an empty recording fake after
successes and failures. Compare ledger histories across the two interfaces
using the same synthetic inputs, identity, IDs and controlled clock. No
development record is an acceptance result. See [partial mappings](m0-scope.json).

## Synthetic bracket rehearsal (M0-21)

This separate terminal exercise is not a service operation or STL fallback.
Its only shape is a unitless solid L: a 40 x 20 x 4 base plus a 4 x 20 x 24
upright above the left edge. Require `mm` or `in` before computing dimensions.
Compare base, back and side down using cyclic XYZ permutations (rotations,
not reflections). Contact is the ideal flat face area, not a print prediction.
Fit stays UNKNOWN. There is no model, machine record, slicer or file exchange.

Present the objective and steps before prompting. Bind each choice to the
report and exact pose in a fresh in-memory DEV ledger. Editing switches to
an unreviewed face without adoption, bounding review to three decisions.
Only explicit accept, reject or defer completes review;
show the decision receipt and simulated Guardian refusal. No decision grants
printer authority. The record expires on exit; no persistence claim.

## Optional bracket suggestion (M0-22)

The no-argument M0-21 rehearsal stays manual. `--scripted` runs a deterministic
stand-in, not AI. `--ollama` is a separate owner-run synthetic experiment.
Require an explicit local-only checkpoint before contacting the daemon.
The operator must first verify disabled cloud features and enforced egress
restrictions outside the application. If uncertain, use manual mode.

One suggestion per session, no replanning, tools or retries. Project only
`base`, `back`, `side` and their `extents_mm` and `contact_mm2` from the
current Ledger report. Apply the strict proposal contract above to both modes.
Resolve cited values locally. Label the source, uncertainty and lack of
qualification. Record disclosure categories and destination, not raw messages
or reasoning. Suggestions never select a face, decide or change fit.

Only the pinned local model in ADR 0002 may receive the synthetic measurements.
Use direct numeric loopback HTTP, no proxies, redirects, pulls or alternate
models. Check the digest before disclosure and reject observed drift.
Unavailability, invalid responses or missing evidence withhold the suggestion
and visibly return control to the operator. No change to the M0 exit criteria.

## M0-S1 owner benchmark

Separate disposable tool, not a Console command or a planner. Require the
M0-22 local-only preconditions and explicit owner confirmation before any
request. No arbitrary prompts, paths, tools, endpoints or model overrides.
Use the same measurement filter, schema, validator and pinned loopback
transport as M0-22. Verify the loaded digest and 4,096-token context.

Two unscored warm-up controls constrain the same prompt to different single
candidate IDs. Observed compliance is evidence, not proof of enforcement.
Then compare ten synthetic measurement sets twice at each combination of
low/medium/high thinking and temperatures 0.1/1.0. One request at a time.
Record first generated and first answer chunk latency separately, never
the chunks. Count invalid or length-limited proposals against both rates.
Quality means choosing the largest contact area, then the lowest Z on ties.
The 15 s target is descriptive, not a gate. No model output is actionable.

## Synthetic preparation (M0-23 and M0-24)

One volatile service per session, one fixed M0-21 bracket. Both interfaces
require `mm` or `in`, priority `contact` (largest contact, then shortest Z)
or `height` (shortest Z, then largest contact), and source `manual`,
`scripted` or `ollama`. Only `ollama` requires a fresh explicit local-only
confirmation, including SUP-01, cloud disabled and external egress blocked.
Use [ADR 0004](../decisions/0004-synthetic-preparation.md) for this mode.
Accept no user text, geometry, endpoint, model name or machine parameters.

Every comparison creates a fresh revision and invalidates previous choices.
Check the model's cited priority field and winning face independently.
Derive the explanation and tradeoff from current Ledger measurements only.
Keep source and suggestion separate from reviewed pose and outcome. Require
explicit `accept`, `reject` or `defer`; no default. Editing before review
selects another face or requests a fresh comparison. Each mutation requires
the current integer version, starting at 0. Increment on success, reject
stale or replayed submissions. Retain DEV history only for this session.
Fit is UNKNOWN; only a simulated Guardian refusal is available.

M0-24 is an owner-started, single-session loopback development tool, not
the persistent-login M0-13 service. Bind to 127.0.0.1 on an ephemeral port.
One-time terminal code exchanged by same-origin POST for a fresh HttpOnly
SameSite=Strict session. Require exact Host, exact Origin on POST, JSON,
CSRF and live session for mutations. No permissive CORS or external assets.
Only the login shell is public. Logout or 15 minutes idle ends the session;
restart for a new code. No secret in URLs, storage, logs or browser history.
The 3D view rotates only the camera, never the approved geometry.
