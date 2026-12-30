# M0-04 · Open for remediation of both findings

[Task](../../specs/001-local-print/tasks.md) · [Handoffs](../../specs/001-local-print/handoffs.jsonl) · [Map](../task-map.html)

## Owner direction · 30 December 2026

Walk 2.1.11 run bb547e5771cb established ten verified transfers. DEC-0015 accepts the supervised workflow only. The owner kept both findings in M0-04. Probe owns verification. No product change or acceptance is recorded here.

- [ ] **M0-04-A · Motion controls.** A later CSS rule can override Pause and reduced motion while static checks pass. Add a regression test that detects both effects in a browser.
- [ ] **M0-04-B · Evidence visibility.** All 38 register entries can be hidden while checks still pass. Require readable, reachable evidence for every cited entry.

### Reproduce before fixing

1. In a fresh temporary directory run the two motion scripts described in Shared Copilot docs/specs/walk-2.1.11.md. Keep the originals unchanged. Use offline Chromium and local dependencies.
2. Verify the unmodified architecture page first. Focus Pause and press Space. Expect paused animation. Emulate reduced motion and expect zero active animations. Confirm all 38 evidence rows are visible.
3. Repeat on override.html. The synthetic late rules currently leave the first animation running in both cases. Repeat the visibility check on hidden.html. All 38 rows exist but zero are visible. The existing static checks accept both copies.
4. Add failing regression cases for both gaps and passing controls for both original pages. Require each mutation to fail for its intended reason. If a future validator rejects a mutation earlier, record that change and retain independent browser coverage.
5. Run the full development suite, record results and complete the human checks below. Keep both items open until the fixes and verification evidence are reviewed.

## Previous remediation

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
