# ForgeMind
Secure local agentic AI platform · MakerGear M3-ID first · SDD baseline v0.4

[Interactive task map](docs/task-map.html) · [Team update process](docs/agents/task-map.md)

Open **ForgeMind.code-workspace** in VS Code. Use Python 3.9+ and run **Tasks → Run Test Task → ForgeMind Verify** or `python3 tools/check.py`. No package installation, external network or live Ollama service is required. The Agent tests use a temporary recording fake on IPv4 loopback.

Start with [requirements](specs/001-local-print/spec.md), [implementation plan](specs/001-local-print/plan.md), [tasks](specs/001-local-print/tasks.md) and [validation](specs/001-local-print/VALIDATION.md). See [team and cross-project sharing](docs/agents/Team.md).

## Walk 2.1.9 · M0-04 remains open

[Review the handoff record](specs/001-local-print/handoffs.jsonl) · [Remediation checklist](docs/agents/m0-04-remediation.md) · [Walk release](https://github.com/leovic0101/shared-copilot/releases/tag/v2.1.9)

The owner accepted supervised orchestration and automatic tracking only. The four transfers are recorded in the task map. M0-02 remains on hold and inspection-only.

## First session with Compass

After checking SUP-01 development isolation, open a new Local Copilot Chat. Click Ask → Compass. Check the [current backlog](specs/001-local-print/tasks.md) before using the [original M0-02 planning prompt](../shared-copilot/docs/GDE-0003_2026-12-28_walk-2.1.7-forgemind-start_v01.html). See the [Walk 2.1.7 manual](../shared-copilot/docs/MAN-0004_2026-12-28_walk-2.1.7-user-manual_v01.html) for Atlas, Bastion and Probe handoffs. Keep T23 and T29 for broader qualification.

The separate Ask command `@walkteam M0-03` runs a fixed synthetic exercise. Review any pending item before new runs. No exercise approves product work.

| Component | Package | Responsibility |
|---|---|---|
| ForgeMind Core | `forgemind.core` | Job revisions, capability registry and workflow state |
| ForgeMind Agent | `forgemind.agent` | Bounded planning and local model adapters |
| ForgeMind Guardian | `forgemind.guardian` | Authorization, safety policy, approval and dispatch broker |
| ForgeMind Console | `forgemind.console` | Operator review, local sessions and intervention |
| ForgeMind Print | `forgemind.print` | MCP tools, geometry, profiles, G-code analysis and isolated OctoPrint adapter |
| ForgeMind Verify | `forgemind.verify` | Automated assertions, traceability and evidence preflight |
| ForgeMind Ledger | `forgemind.ledger` | Immutable artifacts, decisions and audit history |

## What runs today

Offline development guides: [Overview](docs/overview.html) · [Architecture](docs/architecture.html).

### Try the built-in bracket (M0-21)

After the SUP-01 development checks, run from the project root:

```sh
PYTHONPATH=src python3 -B -m forgemind.console.bracket
```

Enter `mm`, `base`, `edit`, `side`, `accept` at the prompts to compare the
largest contact face with the shortest pose. Alternatively, reject or defer.
Each face can be reviewed once. The DEV receipt is for the selected pose
only. The in-memory ledger disappears on exit. Expect `Fit: UNKNOWN`,
`Print: BLOCKED` and `Printer requests: 0` regardless of the final choice.
No file arguments, external geometry, model, export or VM are involved.

### Ask for an orientation suggestion (M0-22)

Start with the offline script, which is **not AI**:

```sh
PYTHONPATH=src python3 -B -m forgemind.console.bracket --scripted
```

Enter `mm`. The script suggests `base`, citing 800 mm^2 of ideal bed contact.
Try `side` and then `reject`. The suggestion is never preselected and does
not change fit, the review or the blocked print outcome.

**Optional owner-run Ollama experiment.** Use only after SUP-01 checks, with
the [pinned local model](specs/001-local-print/decisions/0002-m0-demonstration-milestone.md)
already installed. Verify the daemon is bound only to `127.0.0.1:11434`,
cloud features are disabled **on the running server** (`OLLAMA_NO_CLOUD=1`
at server startup; see the [Ollama FAQ](https://docs.ollama.com/faq)), and
OS controls block its external traffic. A client environment variable or
loopback address alone cannot establish this. Do not proceed if uncertain.

```sh
PYTHONPATH=src python3 -B -m forgemind.console.bracket --ollama
```

After choosing units, `manual` skips all requests. `local` confirms the
above checks and permits one suggestion using only the three face IDs,
dimensions and contact areas. No model downloads, redirects or automatic
retries. The console checks the installed `gpt-oss:20b` tag and digest
before and after inference. A tag check cannot authenticate the daemon.
If the model is unavailable, the digest differs or the reply is invalid,
the console reports why it withheld the suggestion. Continue manually.
This experiment is not model qualification or M0 exit evidence.

### Compare contact and height (M0-23)

The [shared workflow](specs/001-local-print/contracts/m0-interfaces.md#synthetic-preparation-m0-23-and-m0-24)
is available in the terminal and browser. Recheck SUP-01 before each startup. Use only the built-in
synthetic bracket. No file input, export, slicer or device access.

From the repository root:

```sh
PYTHONPATH=src python3 -B -m forgemind.console.bracket --prepare
```

1. Choose units `mm` or `in`, then priority `contact` (largest ideal
   contact area) or `height` (shortest Z).
2. Choose `manual` for no model or `scripted` for an offline stand-in.
   Only the owner may choose `ollama`, after the
   [M0-22 external checks](#ask-for-an-orientation-suggestion-m0-22).
   Only `ollama` prompts for `local` to confirm those checks or `manual`
   to skip inference. If advice is withheld, continue manually.
3. Compare the measurements. With `mm`, `base` has the most contact
   (800 mm², 28 mm high); `side` is shortest (256 mm², 20 mm high).
   A suggestion does not select a face. Choose `base`, `back` or `side`,
   then explicitly `accept`, `reject` or `defer` that pose.
4. Enter `again` for a fresh comparison or `done` to exit. A new comparison
   invalidates the previous choice. DEV history lasts only for the session.
   Expect fit UNKNOWN, printing BLOCKED and zero fake printer requests
   even after `accept`.

### Review in the synthetic Web Console (M0-24)

After the same startup checks, the owner starts the server from the project
root in a **private interactive terminal**:

```sh
PYTHONPATH=src python3 -B -m forgemind.console.web
```

1. No browser opens automatically. Open the printed numeric loopback URL
   (`127.0.0.1` with the printed port) yourself. Type the one-time terminal
   code into the sign-in page. **Never share the code** or put it in the
   URL. Do not enter real credentials or set up a login file.
2. Use the same units, priority, source and explicit review choices as
   [terminal preparation](#compare-contact-and-height-m0-23). The same
   owner checks apply before opting into Ollama. Compare poses side by
   side; rotating the 3D view moves the camera, not the selected face.
   Review session history and the simulated refusal.
3. Log out when finished. Logout or 15 minutes idle ends the session.
   Press **Ctrl+C** in the terminal to stop the server. Restart for a new
   code and a fresh session.

### Benchmark local Ollama (M0-S1, operator only)

The first run stopped before scoring. [ADR 0004](specs/001-local-print/decisions/0004-synthetic-preparation.md)
records six later summaries covering 120 trials, not a full archive.
Both low-thinking settings scored 20/20 correct on the contact-first task.
At temperature 1.0 the observed p95 time to the first answer chunk was
2.712 s versus 2.963 s at 0.1. Control outcomes and full memory-pressure
history remain unknown. This did not test height-first advice or qualify
the model. Only the opt-in M0-23 experiment recommends low / 1.0;
M0-22 stays at low / 0.1.

For builds with `tools.m0_s1`, first verify SUP-01 and the
[local-only prerequisites](specs/001-local-print/VALIDATION.md#m0-s1-operator-only-benchmark).
Reserve the trusted Ollama listener at `127.0.0.1:11434` exclusively for
the pinned, unqualified `gpt-oss:20b`. Verify cloud features are off on
the daemon and the OS blocks external egress. If unsure, stop.

From the repository root, run without arguments:

```sh
PYTHONPATH=src python3 -B -m tools.m0_s1
```

Type `local` at the prompt only after those checks. Expect two warm-ups
and 120 serial synthetic trials. Keep the JSON Lines from stdout private
and outside the workspace. This is a development comparison, not acceptance.

### Development checks

The [matrix](specs/001-local-print/contracts/traceability.json) maps every SHALL to scenarios and engineering tasks. tests/test_trace.py checks all 31 mappings and overall coverage (AT-29). tests/test_policy.py exercises selected ACT-09, ACT-03, SEC-05 and HITL-04 behaviors in memory. The feature test_verify.py exercises structural preflight for VER-03, VER-05 and VER-06 (AT-30/31). None of these tests grants product acceptance. All full scenarios remain pending.

M0 has a [threat model](specs/001-local-print/contracts/m0-threat-model.md) and
[shared contracts](specs/001-local-print/contracts/m0-interfaces.md). Synthetic
tests exercise ForgeMind Core revisions, ForgeMind Ledger persistence and
ForgeMind Guardian refusal. The full M0 demo is not yet available.
[Worker limits](specs/001-local-print/decisions/0003-m0-worker-limits.md)
block STL processing. No model is used by default. No slicer, physical
adapter, release authorization or cloud integration is enabled.
