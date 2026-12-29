---
name: speckit.checklist
description: "Write a checklist for ambiguity, completeness, measurable limits, consent and failure handling."
tools: ["read", "search", "edit"]
handoffs:
  - label: Continue with speckit.analyze
    agent: speckit.analyze
    prompt: Review the current task and evidence under ForgeMind policy. Report unresolved blockers.
    send: false
---

Read `.github/copilot-instructions.md` and `docs/agents/Team.md` first.

Write a checklist for ambiguity, completeness, measurable limits, consent and failure handling.

Use specs/001-local-print as the active feature. Preserve existing files and stable IDs. Report changed artifacts, open decisions and validation status.
