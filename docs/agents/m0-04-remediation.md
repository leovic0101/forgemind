# M0-04 · Open for verification

[Task](../../specs/001-local-print/tasks.md) · [Handoffs](../../specs/001-local-print/handoffs.jsonl) · [Map](../task-map.html)

Walk 2.1.10 run 54425f2df943, 30 December 2026. Probe examined the original documents, Forge chose reviewed edits and Sentinel recommended keeping the task open. Compass returned the results to the owner. The owner accepted Walk coordination and tracking only under DEC-0014. See Shared Copilot VAL-0027 for the six verified transfers.

- [x] Require an approved action and observable result for each ASSUMED entry. Blank and meaningless steps fail. Reviewed wording must be updated deliberately for future assumptions.
- [x] Show stable evidence IDs on both pages. Check 38 entries and 47 links per page, keyboard focus, Back, animation, reduced motion and narrow layouts in offline Chromium.
- [x] Rerun development checks. Fifteen original failing subcases were resolved. All eight documentation tests passed within the 129 passing checks.
- [ ] Record human observations below. Product approval remains pending.

## Repeat the review

1. From ForgeMind run `python3 -B tools/check.py`. Expect both suites to pass. Record the actual totals, date, macOS version, browser version, reviewer and build in an M0-04 validation note under docs/agents. For each step record expected result, observed result and pass, fail or blocked.
2. Open [overview](../overview.html) and [architecture](../architecture.html) locally with the browser offline. Repeat on both. Tab to a reference, press Return and compare its label to the destination. Use Back to return. In architecture check E21 first and E1 seventh. A list position must never substitute for an ID.
3. Turn on VoiceOver with Command-F5, repeat the link test and record the spoken ID, status and focus destination. Confirm that Pause works with Space. Enable Reduce Motion and reload. Expect no automatic motion. Restore the original settings afterward.
4. Use actual 400% browser zoom on a 1280-pixel wide window. Read every evidence row and operate the links and pause control. Record any clipping, overlap or lost focus. Record blocked if the browser cannot reach that zoom. Reset zoom afterward.
5. Review each ASSUMED action for a reproducible procedure and measurable result. For E15 require a fresh, attributable synthetic M0-S2 trial with build, date, input identity, peak memory and termination time. Require at most 2 GiB and 60 seconds. Missing or stale evidence leaves M0-S2 blocked. This review authorizes no trial or device action.
6. Compare VER-02 and NET-04 in the task with AT-29 and AT-01 respectively in specs/001-local-print/contracts/traceability.json. Record whether task-level coverage is explicit. Static tests alone cannot detect every CSS override or prove offline cold boot. Record runtime qualification separately.

Keep M0-02 on hold and inspection-only. No product acceptance, export, print or release follows from these checks.
