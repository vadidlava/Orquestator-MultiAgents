# Orquestator MultiAgents

A multi-agent orchestrator for **OpenCode**, **Codex**, and **Claude Code**. It plans work, delegates to specialized agents, and verifies the results.

## Quick start

With Git and your chosen harness installed, run the installer from your project root.

### macOS and Linux

```sh
curl -fsSL https://raw.githubusercontent.com/vadidlava/Orquestator-MultiAgents/main/install.sh | sh
```

### Windows

```powershell
irm https://raw.githubusercontent.com/vadidlava/Orquestator-MultiAgents/main/install.ps1 | iex
```

Choose a harness when prompted. Run the same command to install or update to the latest stable release. The installer reports conflicts with local edits.

| Harness | Start the orchestrator |
| --- | --- |
| OpenCode | Open the project and select `orchestrator`. |
| Codex | Open a new Codex session from the project root. |
| Claude Code | Run `claude --agent orchestrator` from the project root. |

## Update or choose a version

Use `--dry-run` on macOS and Linux or `-DryRun` in PowerShell to preview the installed and target versions and any file changes. Omit the release option to use the latest stable release.

```sh
curl -fsSL https://raw.githubusercontent.com/vadidlava/Orquestator-MultiAgents/main/install.sh | sh -s -- --harness codex --release v0.1.0 --dry-run
```

```powershell
& ([scriptblock]::Create((irm 'https://raw.githubusercontent.com/vadidlava/Orquestator-MultiAgents/main/install.ps1'))) -Harness codex -Release v0.1.0 -DryRun
```

Remove the preview flag to apply. Existing installations without version metadata keep their file history when upgraded.

## What gets installed

| Harness | Agents and configuration | Skills and commands |
| --- | --- | --- |
| OpenCode | `.opencode/agents/` | `.agents/skills/` and `.opencode/commands/` |
| Codex | `.codex/agents/`, `.codex/orchestrator.md`, and default `.codex/config.toml` | `.agents/skills/` with command metadata in `agents/openai.yaml` |
| Claude Code | `.claude/agents/` | `.claude/skills/` with user-invoked commands |

All three install project, plan, workflow, and evaluation templates in `templates/` and record the installed version and managed file hashes in `.orquestator/<harness>.json`. Codex also adds a startup block to the active `AGENTS.md` or `AGENTS.override.md`.

Use `/optimizing-plan` and `/saving-context-handoff` in OpenCode and Claude Code, or `$optimizing-plan` and `$saving-context-handoff` in Codex.

## Architecture

![The orchestrator uses shared skills, delegates work to specialists in the selected harness, and records task state in PLAN.md.](assets/orchestrator-architecture.svg)

## Build and test

From `develop`, use Python 3.9 or later to generate the ZIP packages and run the tests.

```sh
python3 scripts/build.py
python3 -B -m unittest discover -s scripts/tests
```

Preview options and ZIP installation are covered in the [installation guide](https://github.com/vadidlava/Orquestator-MultiAgents/blob/develop/docs/01-orquestator-vault/Operations/Installation%20and%20Validation.md).
