# ForgeMind engineering team

[Project policy](../../.github/copilot-instructions.md) · [Role guides](../../.github/role-guides/README.md)

The ten shared roles use project-specific instructions from the role guides. The nine local speckit.* workflows are independent of the Spec Kit CLI.

Compass coordinates planning, Atlas designs, Forge implements, Probe tests, Sentinel reviews, Anchor handles operations and Scribe maintains documentation. Only a human can authorize release.

## Task updates

**Compass owns the [backlog](../../specs/001-local-print/tasks.md).** At each handoff, the task owner reports the task ID, completed work, evidence, untested paths and blockers. Probe supplies independent test results where required. Before reporting completion, Compass checks the evidence against the task, updates its row and names the next owner for any remaining work. If Compass is not running, the coordinating agent records the update directly.

Scribe keeps the roadmap and validation documentation in sync at milestones and updates traceability when scope changes. Do not wait for a milestone to record progress. A completed development step is not human acceptance.

## Shared installation

The ten roles live in `/Volumes/dev/development/shared-copilot/agents`. Both workspace and folder settings use a relative location from this project root. If moved, recalculate that path in both settings files. Mount the development volume before opening the project. Keep safety constraints in project policy and role guides. The source digests document the original migration only.

## Read-only specialists

Bastion reviews security design. Scout researches evidence. Lens evaluates UX and accessibility. Follow the corresponding guide in .github/role-guides/. All three advise without approving, editing or executing.
