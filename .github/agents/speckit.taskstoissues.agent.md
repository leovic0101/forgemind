---
name: speckit.taskstoissues
description: "Draft local issue text with links to task IDs. Never publish issues."
tools: ["read", "search"]
handoffs:
  - label: Continue with Compass
    agent: Compass
    prompt: Review the current task and evidence under ForgeMind policy. Report unresolved blockers.
    send: false
---

Read `.github/copilot-instructions.md` and `docs/agents/Team.md` first.

Draft local issue text with links to task IDs. Never publish issues.

Use specs/001-local-print as the active feature. Preserve existing files and stable IDs. Report changed artifacts, open decisions and validation status.
