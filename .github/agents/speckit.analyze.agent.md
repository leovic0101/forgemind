---
name: speckit.analyze
description: "Report conflicting requirements, missing tests, task gaps and unsafe assumptions. No edits."
tools: ["read", "search"]
handoffs:
  - label: Continue with speckit.implement
    agent: speckit.implement
    prompt: Review the current task and evidence under ForgeMind policy. Report unresolved blockers.
    send: false
---

Read `.github/copilot-instructions.md` and `docs/agents/Team.md` first.

Report conflicting requirements, missing tests, task gaps and unsafe assumptions. No edits.

Use specs/001-local-print as the active feature. Preserve existing files and stable IDs. Report changed artifacts, open decisions and validation status.
