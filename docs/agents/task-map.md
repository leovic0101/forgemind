# Keep the ForgeMind task map current

Open [the task map](../task-map.html) in a browser. It works offline as a single file. Reload after an update. A copied file stays at the revision you copied. Keep it local because it contains project notes.

## Reading a handoff

1. Search for the task ID. Hover or focus the result to preview the owner, objective, latest note, next step and prerequisites. Select it for the full record.
2. Choose **Task focus**. Follow arrows from prerequisites on the left to dependent work on the right. Select any neighbor to follow its chain.
3. Choose **Dependency map** for the whole project or a phase. Scroll horizontally and vertically. Selecting a card highlights direct links. Use **List** to filter by owner or state. **Reset** returns to the first blocker, hold or task.
4. Compare **Work recorded** with **What remains**. Open means no progress note was recorded. Progress includes partial steps. Checked reflects the parent checkbox. A phase gate groups its tasks for navigation and requires independent evidence. Dependencies constrain promotion, so early simulations may have evidence while upstream tasks remain open.

## At every handoff

This extends [Team task updates](Team.md#task-updates). Use the existing approval process. Updating the map adds no approval and grants no permissions.

1. The owner reports the ID, completed step, reproducible evidence, untested paths, blockers, changed dependencies and next owner. Independent reviewers submit their own findings first. Exclude secrets and private data.
2. Compass or the authorized coordinator checks the evidence and updates [tasks.md](../../specs/001-local-print/tasks.md). Keep dependency IDs in the task header. Preserve prior notes. Replace the last Next line as work advances. Use the existing row format and two spaces before each nested bullet. For example, a fictional handoff might add the following lines.

   ```markdown
     - [x] **2026-12-29 · Probe:** Synthetic fixture passed. Evidence in the local test log.
     - **Blocked:** Target environment unavailable.
     - **Next:** Anchor to confirm the environment before Probe repeats the check.
   ```

   Record **Resumed:** with evidence when a blocker clears. Use **Hold:** for paused work and **Title:** for a short card name. Keep the parent unchecked until full evidence is accepted. The M0-02 inspection hold is enforced separately in the renderer. Changing that boundary requires a separate decision. Scribe reviews labels and remaining work, especially when editing [plan.md](../../specs/001-local-print/plan.md) or changing scope.

3. Run **Tasks → Run Test Task → ForgeMind Verify** from the workspace. It regenerates the page before development checks. For a documentation-only refresh, run `python3 tools/task_map.py` from the project root. Never edit the generated page directly.
4. Probe checks `python3 tools/task_map.py --check` and compares the changed task, one prerequisite and one dependent where applicable. Confirm the status, owner, evidence and remaining work agree with the source. A fresh page alone does not establish that tests passed. Report verification failures separately.
5. Compass returns the task ID, [map](../task-map.html), snapshot fingerprint, verification result and next owner. If permissions or validation prevent an update, identify the outstanding step and treat the last page as potentially stale. Never bypass a hold to update the report.

## Maintaining the renderer

The page depends on the backlog, phase exit criteria, tools/task_map.py and tools/task_map.template.html. New tasks use their goal unless given a Title. An explicit Next overrides editorial reminders for unfinished work except the protected hold. Update the reminders if the baseline changes. Unknown references, duplicate IDs and cycles stop regeneration. Correct the source or extend the parser with tests before publishing. The fingerprint identifies the backlog and plan. The freshness check compares the complete rendered file.
