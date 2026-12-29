# ADR 0004 · M0-S1 / M0-23 · Synthetic preparation

**Development decision · 2026-12-28.** No approval, requirement acceptance
or promotion. `gpt-oss:20b` remains **UNQUALIFIED**.

- **M0-S1** · PLT-03, PLT-05, OPS-01 · partial AT-07, AT-08. Which settings
  return a valid, correct suggestion within a fixed generation budget?
- **M0-23** · SEC-03, PLT-03, PLT-05, PLT-06, GEO-04, GEO-05, HITL-02,
  HITL-06, ACT-09 · partial AT-07, AT-08, AT-11, AT-17, AT-24, AT-26.
  An operator compares faces of the built-in synthetic bracket by a chosen
  priority and retains control of the decision.

## Decision

Recommend **low thinking, temperature 1.0, 4,096-token context and a
512-token generation cap** only for the new opt-in M0-23 experiment.
Keep [M0-22](../contracts/m0-interfaces.md#optional-bracket-suggestion-m0-22)
at **low / 0.1** and the default rehearsal manual. No new dependencies,
permissions or model downloads. Disabling M0-23 leaves both existing paths
unchanged.

## M0-S1 comparative evidence

**Earlier failed run, retained separately.** The first unscored `back`
control aborted with `INVALID_INPUT: unexpected stream frame` (exit 1,
zero scored trials). A synthetic Ollama 0.40.26 `prompt_eval_cached_count`
field reproduced the rejection. The original frame was not captured, so
the cause remains unconfirmed. See the [M0-S1 record](../tasks.md).

**Later observation.** The VS Code task
[ForgeMind M0-S1 — Owner benchmark](../../../.vscode/tasks.json) produced
six summaries covering 120 scored trials. Only the summaries and terminal
tail were visible. No retained run archive is established. The complete
memory-pressure history and outcomes of the unscored `back` and `side`
controls are unknown. The summaries do not establish structured-output
enforcement, safe rejection of every invalid reply or an archived smoke run.

The [protocol](../VALIDATION.md#m0-s1-operator-only-benchmark) uses the
[pinned model and host](0002-m0-demonstration-milestone.md#owner-inputs),
ten synthetic measurement cases twice per setting, serially without
retries, at the context and cap above. Correct means schema-valid **and**
choosing maximum ideal contact, breaking ties by minimum Z. Both rates
use all 20 trials per row. Capped replies count against both.

| Thinking | Temperature | Valid / 20 | Correct / 20 | Capped | p95 first generated (s) | p95 first answer (s) | Answer n | Missing answers |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Low | 0.1 | 20 | 20 | 0 | 0.403 | 2.963 | 20 | 0 |
| Low | 1.0 | 20 | 20 | 0 | 0.123 | 2.712 | 20 | 0 |
| Medium | 0.1 | 18 | 18 | 2 | 0.427 | 9.671 | 18 | 2 |
| Medium | 1.0 | 18 | 18 | 2 | 0.427 | 9.352 | 18 | 2 |
| High | 0.1 | 0 | 0 | 20 | 0.412 | — | 0 | 20 |
| High | 1.0 | 1 | 1 | 19 | 0.118 | 7.503 | 1 | 19 |

The [runner](../../../tools/m0_s1.py) times the first nonempty thinking
or answer chunk separately from the first nonempty answer chunk, not exact
tokens or completed replies. Each p95 uses rank `ceil(0.95 × n)` of
observations for that clock. No answer means no answer latency, not zero.
The high / 1.0 answer statistic represents just one observation.

**Interpretation.** Both low settings yielded 20/20 correct without hitting
the cap. Low / 1.0 had the lower observed p95 on both clocks. Compared with
the model default of medium / 1.0, it yielded two more correct answers and
a first-answer p95 of 2.712 rather than 9.352 seconds. High thinking
hit the cap in 39 of 40 trials despite fast first chunks. All first-generated
p95 values were below the descriptive OPS-01 target of 15 seconds; M0 has
no speed gate. These repeated cases on one model do not establish a general
temperature advantage, replace the two-model AT-08 workload or qualify a
different prompt. **The benchmark did not test operator-selected priorities
or shortest height as the primary objective.**

## M0-23 decision boundary

1. **Compare locally.** Require explicit units and a choice of **largest
   ideal contact** or **shortest height**. Use only the three poses in the
   [fixed bracket report](../../../src/forgemind/print/bracket.py). For
   `mm`, base offers 800 mm² at 28 mm Z; side offers 256 mm² at 20 mm Z.
   Base wins on contact, side on height. These are geometric comparisons,
   not predictions of adhesion, print time or fit.
2. **Make inference optional.** Manual comparison needs no model. Use a
   scripted stand-in or recording fake for tests. Live advice requires
   explicit owner opt-in and the M0-22 local-only checks: SUP-01 separation,
   cloud disabled, external egress blocked and the pinned model on direct
   loopback. ForgeMind Agent maps the priority to a fixed instruction and
   sends only offered IDs, `extents_mm` and `contact_mm2` as case data.
   One bounded chat, no tools, retries or alternate endpoints.
3. **Verify before explaining.** Apply the [strict proposal contract](../contracts/m0-interfaces.md)
   to `candidate_id` and `report_keys` only. Require the relevant citation
   and independently check the choice against the current report and
   priority. Generate the rationale locally from ForgeMind Ledger values,
   citing the winning metric and showing the tradeoff with the alternative.
   Never display or log model reasoning or raw replies. Label live advice
   AI-generated and unverified. On missing evidence, drift, timeout,
   truncation, invalid citations or a conflicting choice, withhold advice,
   state the reason and keep manual review available.
4. **Leave the decision to the operator.** ForgeMind Console never preselects
   a face. Allow inspection, change, rejection or deferral. Invalidate stale
   advice on changes. Keep decisions in memory only, labeled DEV and
   synthetic. Fit stays UNKNOWN. ForgeMind Guardian refuses printing;
   the recording fake must receive zero requests on every path.

No STL files, file exchange, slicer, privileged adapter or devices.
[GEO-02 and M0-S2](0003-m0-worker-limits.md) still block M0-06. This
exercise neither substitutes for M0-10 through M0-15 nor changes the
[M0 exit criteria](0002-m0-demonstration-milestone.md#m0-exit-criteria).

## M0-24 session boundary

The owner selected one local, session-only web view of the M0-23 service,
including manual, scripted and explicitly confirmed local inference. No new
packages. The disposable server listens only on numeric loopback and uses
a single-use terminal code, not a persistent user identity. Protect the
terminal and use a trusted browser. No password file, installation or LAN
access. Stop the server to discard the session and return to CLI-only use.
M0-13 login controls and independent M0-14 replay remain separate obligations.
