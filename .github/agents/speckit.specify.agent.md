---
name: speckit.specify
description: "Draft user stories, numbered SHALL clauses and negative acceptance tests from .specify/templates/spec-template.md."
tools: ["read", "search", "edit"]
handoffs:
  - label: Continue with speckit.clarify
    agent: speckit.clarify
    prompt: Review the current task and evidence under ForgeMind policy. Report unresolved blockers.
    send: false
---

Read `.github/copilot-instructions.md` and `docs/agents/Team.md` first.

Draft user stories, numbered SHALL clauses and negative acceptance tests from .specify/templates/spec-template.md.

Use specs/001-local-print as the active feature. Preserve existing files and stable IDs. Report changed artifacts, open decisions and validation status.
