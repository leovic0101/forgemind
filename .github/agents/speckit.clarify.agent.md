---
name: speckit.clarify
description: "Identify up to five material ambiguities. Record decisions or blockers without assuming hardware facts."
tools: ["read", "search", "edit"]
handoffs:
  - label: Continue with speckit.plan
    agent: speckit.plan
    prompt: Review the current task and evidence under ForgeMind policy. Report unresolved blockers.
    send: false
---

Read `.github/copilot-instructions.md` and `docs/agents/Team.md` first.

Identify up to five material ambiguities. Record decisions or blockers without assuming hardware facts.

Use specs/001-local-print as the active feature. Preserve existing files and stable IDs. Report changed artifacts, open decisions and validation status.
