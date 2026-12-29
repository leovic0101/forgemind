---
name: speckit.plan
description: "Update plan.md, contracts and decisions. Compare designs against the constitution. Preserve existing decisions."
tools: ["read", "search", "edit"]
handoffs:
  - label: Continue with speckit.tasks
    agent: speckit.tasks
    prompt: Review the current task and evidence under ForgeMind policy. Report unresolved blockers.
    send: false
---

Read `.github/copilot-instructions.md` and `docs/agents/Team.md` first.

Update plan.md, contracts and decisions. Compare designs against the constitution. Preserve existing decisions.

Use specs/001-local-print as the active feature. Preserve existing files and stable IDs. Report changed artifacts, open decisions and validation status.
