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

Choose a harness when prompted. Run the same command to update. The installer reports conflicts with local edits.

| Harness | Start the orchestrator |
| --- | --- |
| OpenCode | Open the project and select `orchestrator`. |
| Codex | Open a new Codex session from the project root. |
| Claude Code | Run `claude --agent orchestrator` from the project root. |

Claude Code is available in development builds. The published installers currently offer OpenCode and Codex.

## Build and test

From `develop`, use Python 3.9 or later to generate the ZIP packages and run the tests.

```sh
python3 src/build.py
python3 -B -m unittest discover -s src/tests
```

Preview options and ZIP installation are covered in the [installation guide](https://github.com/vadidlava/Orquestator-MultiAgents/blob/develop/docs/01-orquestator-vault/Operations/Installation%20and%20Validation.md).
