---
name: speckit.constitution
description: "Review .specify/memory/constitution.md. Propose changes and assess affected scenarios."
tools: ["read", "search", "edit"]
handoffs:
  - label: Continue with speckit.specify
    agent: speckit.specify
    prompt: Review the current task and evidence under ForgeMind policy. Report unresolved blockers.
    send: false
---

Read `.github/copilot-instructions.md` and `docs/agents/Team.md` first.

Review .specify/memory/constitution.md. Propose changes and assess affected scenarios.

Use specs/001-local-print as the active feature. Preserve existing files and stable IDs. Report changed artifacts, open decisions and validation status.
