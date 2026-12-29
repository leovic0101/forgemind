# ADR 0003: M0 geometry worker limits

Status: **Proposed, not approved** (2026-12-28). M0-S2, GEO-02, partial
AT-10. Blocks M0-06. No change to the specification, execution permissions,
dependencies or release criteria.

**Owner direction, 2026-12-28:** evaluate a constrained offline guest with
a hard memory limit, no network and no credentials. This selects an
investigation, not an installation or an approved isolation mechanism.

## Observations

Disposable standard-library experiments on Darwin arm64, Python 3.9.6,
with synthetic data and no controller or model. The child used `-I -B`,
an empty environment and pipes. These settings are not OS isolation.

| Experiment | Observation |
|---|---|
| Set both `resource.RLIMIT_AS` values to 2 GiB in a disposable child. Repeat with only the soft limit changed in another process. | Both raised `ValueError: current limit exceeds maximum limit`. `RLIMIT_AS` and `RLIMIT_RSS` both mapped to resource 5. |
| Count 1,600 blocks of 65,536 zero bytes and one extra byte in a child. | The simulated counter rejected 104,857,601 bytes in 0.0301 s; maximum child RSS 12,730,368 bytes. |
| Stream that actual byte sequence over stdin to a fresh child. Read in 65,536-byte chunks, rejecting above 100 MiB; use `time.monotonic` and Darwin `resource.getrusage(RUSAGE_CHILDREN).ru_maxrss` in the parent. | `LIMIT` at 104,857,601 bytes, exit 42, elapsed 0.0454 s, peak child RSS 12,877,824 bytes. This measures the input guard, not mesh parsing. |
| Set a 0.25 s parent timeout on a child sleeping for 5 s. | `subprocess.run` raised `TimeoutExpired` after killing and reaping the child in 0.2559 s. This is not a full 60 s stress test. |

The observed input rejection was below both thresholds. A child that
allocates unexpectedly during parsing is a different case. Low observed RSS
does not prove a hard limit. No pressure test, network isolation, file
isolation or credential separation was established by these experiments.

## Options for the owner

1. **Recommended: keep GEO-02 unchanged.** Require an independently enforced
   worker boundary with at most 2 GiB, no network or credentials, restricted
   filesystem access and a parent deadline covering input, processing and
   output. Verify the boundary on the target host before enabling M0-06.
   A constrained offline guest is a candidate, not a provisioned dependency.
   It adds setup, maintenance and resource costs.
2. Keep geometry unavailable while evaluating a different local worker
   environment. Continue the independent synthetic and documentation work.
   This avoids provisioning changes but delays the demonstration.

In either case enforce the 100 MiB pre-check and streaming cap, two million
triangles, bounded output and a wall-clock kill. These are defense in depth,
not substitutes for the memory limit. A relaxed development limit would
require a separate reviewed scope decision; none is made here.

Re-test limit failures, timeout cleanup and original-byte preservation with
synthetic inputs in the chosen boundary. If enforcement is missing or
ambiguous, do not start the worker. No fallback to in-process parsing.

## Offline guest evaluation: M0-S2 follow-up

Atlas owns feasibility; Anchor prepares a disposable test environment only
after separate provisioning authorization. Probe independently replays the
checks. The candidate is a dedicated guest for one worker, not a second
copy of the development desktop. Keep the trusted service, model, database,
export directory and supervising clock outside. Use a bounded host-controlled
byte channel, not a shared folder. No production inputs, devices or routes.

| Check before M0-06 | Required observation |
|---|---|
| Memory | The host enforces at most 2 GiB of guest RAM with no expansion. Disable guest swap. Record the actual lower budget left to the worker after boot. A smaller test cap must stop a synthetic over-budget allocation without affecting the host. Merely reporting a nominal RAM setting is insufficient. |
| Isolation | Inspect the effective guest configuration: no network device, host network forwarding, clipboard, shared mounts, device passthrough, inherited secrets or production access. Only the reviewed data channel is present. A disposable synthetic marker outside that channel stays inaccessible. |
| Input and time bounds | Replay boundary and over-limit byte and triangle counts. Stall the channel and the worker separately. The host must terminate the whole job, including descendants and blocked I/O, within 60 seconds and reap it before admitting another. |
| Integrity and recovery | Preserve original hashes. Reject oversized, incomplete or invalid responses. A terminated guest leaves no usable report or export. Restart from a known clean image and repeat with fresh synthetic data. |

**Unverified:** guest runtime and image availability, provenance, channel
implementation, effective memory enforcement, timing and recovery. No guest
was configured or run. Record the selected runtime, dependencies, rollback
and measurements before changing this decision.
