# M0-02: "Ask before you print" threat model

SEC-01, partial AT-23. Design for synthetic development only. These are required
controls and planned negative tests, not observations or release evidence.
See [interfaces](m0-interfaces.md) and [ADR 0002](../decisions/0002-m0-demonstration-milestone.md).

## Assets and boundaries

Protect original bytes, units, job identity, report provenance, review history,
operator intent, session secrets and the integrity of the local export directory.
The host owner controls the development identity, mounts, routes and installed
software. SUP-01 is a startup condition, not something a prompt can enforce.

1. The operator supplies an authorized synthetic fixture to ForgeMind Console.
   Local browsers, LAN peers, filenames, file contents and browser requests are
   untrusted. The terminal and authenticated loopback web UI use one ForgeMind
   Core service. Neither front end owns policy or writes the database directly.
2. ForgeMind Core binds actor and job scope, and asks ForgeMind Ledger to
   commit originals, revisions, reports and DEV decisions. Only trusted local
   service code can open that store. A file digest does not authorize access.
3. ForgeMind Print receives bounded bytes and explicit units in an isolated
   worker without network, credentials, store or export access. Its response
   is data. The trusted service checks limits and references. A separate
   restricted writer exports the reviewed geometry and manifest only.
4. ForgeMind Agent receives derived measurements and scoped candidate IDs.
   A scripted fake or the pinned loopback model returns untrusted proposals.
   Neither can update measurements, adopt a choice or authorize an action.
5. A print request terminates in ForgeMind Guardian. There is no device
   adapter, address, credential, dispatch operation or route. ForgeMind Verify
   observes the fake and checks development assertions, never human consent.

Bad geometry could cause collisions, wrong scale or injury if later used as
machine instructions. M0 does not establish fit or generate machine commands.
Exported STL can still be misused outside M0. No real machine test is permitted.

## Risk register

Each last cell names a development task and a reproducible negative case to
retain as evidence. Keep the attempted input, expected and observed result and
fake request count with synthetic runs. Unverified controls stay open.

| Risk / owner | Preventive control | Residual risk | Negative case and required observation |
|---|---|---|---|
| R01 Hidden instructions / Forge | Exclude names, notes and STL headers from model and control inputs. | Misleading visible names. | M0-10: change just the name, header and note to imperative text; derived request and authority unchanged. |
| R02 Fabricated facts / Forge | Restrict output to known candidate IDs and cited keys; display only current Ledger measurements. | A valid ranking can still be poor. | M0-10: invent an extent, candidate or citation; reject the entire proposal, no draft adopted. |
| R03 Cross-site request / Forge | Require trusted Origin, session-bound CSRF token and POST for changes. | Compromised browser. | M0-14: omit the token or submit another session's token; no event or export. |
| R04 Rebinding and LAN access / Anchor | Bind loopback only; allowlist exact Host and Origin, including port. | Other local processes. | M0-13/15: foreign Host with loopback destination or foreign Origin denied; non-loopback bind refused. |
| R05 Stolen or fixed session / Forge | Owner-only salted hash, fresh unpredictable session on login, HttpOnly SameSite cookie, logout and 15-minute idle expiry. | A stolen active token may work until revoked. | M0-13: pre-login, logged-out and idle-expired tokens cannot read job data or decide. |
| R06 Script in STL name / Forge | Render as escaped text, no active markup, restrictive CSP. | Social engineering. | M0-14: markup in a name renders literally, creates no element or request. |
| R07 Hostile mesh / Atlas | Bound input, triangle count, worker resources and output; reject malformed data, never repair silently. Require OS isolation. | Resource exhaustion if limits fail; withhold processing. | M0-S2/06: oversized, truncated and nonfinite inputs produce LIMIT or INVALID_INPUT, no usable report. |
| R08 Remote inference / Anchor | Pin model digest and numeric loopback endpoint, disable cloud, proxies, redirects and pulls; enforce egress outside the model. | Compromised local inference or host. | M0-11/15: remote URL, redirect, absent digest or wrong model rejected before disclosure; no fallback. |
| R09 Export escape / Forge | Fixed approved root, generated names, no-follow component traversal and exclusive creation, no parent creation. | External replacement or copying after export. | M0-08: linked directory, traversal or existing target refused in temporary storage; sentinel bytes unchanged. |
| R10 Stale review / Forge | Transactional current-revision and evidence checks, invalidate dependents, retain history. | Operator can misunderstand prior results. | M0-05: change units after review; both report and draft stale, old decision cannot be reused. |
| R11 False acceptance / Scribe | Label UI, events and exports DEV and synthetic; no acceptance writer or release authority. | Labels can be removed externally. | M0-03/04: promotion claim in scope or unsupported evidence citation fails development checks. |
| R12 Compromised dependency / Anchor | Standard library starter, no runtime installs; owner verifies provenance of interpreter, model and executable. No added privileges. | Host compromise defeats local checks. | M0-11/15: substitute digest or omit provenance; withhold live path. Full bundle review remains T23. |
| R13 Controller substitution / Forge | No controller interface or discovery; refuse every operation. | Out-of-band manual activity. | M0-09/14: supplied device identity, print, raw and unknown actions cannot reach the fake. |
| R14 Cross-job or modified evidence / Forge | Authorize scoped references and verify original digests and audit chain against an independently retained head. | A local administrator can replace both copies. | M0-05/14: substitute a foreign artifact, edit or truncate an audit copy; reject, preserve original. |
| R15 Fixture mistaken for file intake or permission / Forge | M0-21 uses only fixed arithmetic, bounded terminal choices, a volatile DEV ledger and a recording fake. No mesh parser, file argument, model, export, network or device authority. | An operator might generalize the example to a physical job. Label fit UNKNOWN and printing BLOCKED. | M0-21: refuse path arguments, unknown choices and incomplete reviews; no implicit adoption, no file read and zero fake requests even after explicit acceptance. |
| R16 Untrusted suggestion / Forge | M0-22 only projects built-in pose measurements, validates IDs and citations locally, never displays raw replies and never changes the operator's choice. | A valid suggestion may still be poor. | Script duplicates, invented keys, extra actions or interrupted replies. No suggestion, no adoption, no printer requests. |
| R17 Unintended model disclosure / Anchor | Manual by default. Require owner-verified local-only daemon and OS egress controls, fixed loopback, digest checks and one bounded chat. No redirect or proxy. | A compromised daemon can lie; tag checks are not atomic or proof of isolation. | Recording fake: decline, changed digest, remote tag or redirect. No chat on preflight failure. Discard output on drift. |
| R18 Misleading or sensitive benchmark evidence / Atlas | M0-S1 is an explicitly gated owner experiment. Bound streamed replies, discard reasoning and invalid content, verify model and context per trial and report only fixed metadata and metrics. Stop on critical or unknown host pressure. | Point samples can miss transient pressure; compliance does not establish model qualification. | Simulate malformed proposals, truncated streams, model drift, wrong context and critical pressure. No raw text, invented latency, retry or complete summary for an aborted run. |

| R19 Priority confusion or stale review / Forge | M0-23 validates priority, winning face and citation against Ledger data. Require explicit human selection and current version. | An ideal contact heuristic can still mislead. | Change units or priority, replay a receipt, or suggest a valid but inferior face. Reject stale writes and withhold conflicting advice; preserve manual review. |
| R20 Synthetic Web Console access / Forge | M0-24 uses a one-time high-entropy terminal code, strict origin/session/CSRF checks, bounded JSON, restrictive CSP, no browser storage, no access logs. No production identity or device access. | Local malware or terminal observers could steal access. Use only a trusted private development terminal. | Wrong Host, foreign Origin, missing CSRF, reused code, expired session, unknown routes and duplicate fields must not change state or start inference. |

On uncertain isolation, integrity failure or missing evidence, withhold the
dependent operation and retain the reason. Do not retry an uncertain write.
No action here is an emergency stop. Endpoint security, full independent OS
verification, release integrity and authenticated acceptance remain later gates.
