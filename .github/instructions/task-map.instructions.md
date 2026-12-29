---
applyTo: "**"
---
# Shared team task map

At every task handoff, including blocked work, the outgoing role supplies the feature, stable task ID, work done, sanitized evidence reference or "unverified", next action and receiving role. Submit independent reviews before sharing findings. Compass or the authorized coordinator appends one JSON line to specs/<feature>/handoffs.jsonl beside tasks.md as part of the handoff. Create it if absent. Example for format only

```json
{"date":"2026-12-29","task":"T001","from":"Forge","to":"Probe","state":"progress","done":"Added fixture","evidence":"tests/example","next":"Verify independently"}
```

Use the actual date, task and evidence. Allowed states are progress, blocked and hold. Record full completion and dependencies only in the authorized backlog. Never change protected inputs, waive a hold, expose private data or grant approval. Never append directly as a read-only role. If recording is outside scope, return a proposed record to the coordinator and flag the map as pending.

The local Team Task Maps extension rebuilds docs/task-map.html from saved files. Before closing a handoff, Compass verifies the new record in the generated page or requests verification by an authorized role. Return the map link, feature, task and next owner. If unavailable or stale, say so explicitly. Probe checks affected dependencies and Scribe maintains clear titles. Keep any unresolved handoff visible until reconciled.

## ForgeMind scope



Follow docs/agents/Team.md and docs/agents/task-map.md at every task handoff, blocker, dependency change or completion. Report the ID, work done, evidence, remaining work, blockers and next owner to Compass. Keep independent reviews separate until submitted. Compass or the authorized coordinator when authorized updates specs/001-local-print/tasks.md, including an explicit Next line. Refresh docs/task-map.html via ForgeMind Verify or python3 tools/task_map.py after the change. Check freshness with python3 tools/task_map.py --check and link the map in the handoff with the task ID and verification outcome. Scribe checks descriptions and Probe verifies the affected paths.

Respect existing scope and permissions. Read-only roles report proposed changes without writing or running unauthorized tools. If refresh or verification is unavailable, report it as pending. Never infer acceptance, release, device authority or a lifted hold from the map. M0-02 remains inspection-only.
