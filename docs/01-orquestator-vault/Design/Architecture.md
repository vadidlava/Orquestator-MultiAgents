---
title: Architecture
tags:
  - orchestrator
  - architecture
---

# Architecture

Orquestator MultiAgents defines the orchestrator and its specialist roles. Each harness loads the agents and handles delegation with its own tools and permissions.

## From source to project

![[Assets/installation-architecture.svg]]

[HTML version of the diagram](../Assets/installation-architecture.html)

The diagram shows the original installation route. The verified `install.sh` and `install.ps1` now download and verify the chosen harness ZIP from the selected GitHub release. The source CLI and ZIP builder combine the shared core with the selected adapter and use the same installer. See [[Installation and Validation]].

| Path | Responsibility |
| --- | --- |
| `install.sh`, `install.ps1` | Public entry points for harness selection and CLI launch. |
| `src/core/roles/` | Shared role descriptions and instructions. |
| `src/core/skills/` | Skills, fixtures, and supporting files. |
| `src/core/templates/` | Plan, project, workflow, and evaluation templates. |
| `src/adapters/` | Startup instructions, role fragments, and harness-specific files. |
| `scripts/validators/` | Python validators shipped with their corresponding skills. |
| `scripts/bundles/` | Renders project files and builds ZIPs. `scripts/build.py` is the build entry point. |
| `scripts/cli.py`, `scripts/installer/` | Expose the installation command and apply files using the same engine as the ZIPs. |

## Integrations

- **Codex** starts from the managed block in the project's active instruction file. Worker definitions live in `.codex/agents/`.
- **OpenCode** registers `orchestrator` as a primary agent. Agent and command files live under `.opencode/`.
- **Claude Code** installs agents in `.claude/agents/` and skills in `.claude/skills/`. Start with `claude --agent orchestrator` from the project root. The `/optimizing-plan` and `/saving-context-handoff` skills require explicit invocation. [Claude Code agents](https://code.claude.com/docs/en/sub-agents), [Claude Code skills](https://code.claude.com/docs/en/skills)

The `.orquestator/` manifest distinguishes installed files from local edits during an upgrade. See [[Decisions]] for the design rationale and [[Orchestrator Workflow]] for how a task runs.
