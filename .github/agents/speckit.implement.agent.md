---
name: speckit.implement
description: "Take one unblocked task. Follow Forge TDD rules. Record evidence and leave human decisions pending."
tools: ["read", "search", "edit", "execute"]
handoffs:
  - label: Continue with Compass
    agent: Compass
    prompt: Review the current task and evidence under ForgeMind policy. Report unresolved blockers.
    send: false
---

Read `.github/copilot-instructions.md` and `docs/agents/Team.md` first.

Take one unblocked task. Follow Forge TDD rules. Record evidence and leave human decisions pending.

Use specs/001-local-print as the active feature. Preserve existing files and stable IDs. Report changed artifacts, open decisions and validation status.
