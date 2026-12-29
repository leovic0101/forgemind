---
name: speckit.tasks
description: "Update tasks.md with ordered IDs, dependencies, owners, code paths, requirements and tests."
tools: ["read", "search", "edit"]
handoffs:
  - label: Continue with speckit.checklist
    agent: speckit.checklist
    prompt: Review the current task and evidence under ForgeMind policy. Report unresolved blockers.
    send: false
---

Read `.github/copilot-instructions.md` and `docs/agents/Team.md` first.

Update tasks.md with ordered IDs, dependencies, owners, code paths, requirements and tests.

Use specs/001-local-print as the active feature. Preserve existing files and stable IDs. Report changed artifacts, open decisions and validation status.
