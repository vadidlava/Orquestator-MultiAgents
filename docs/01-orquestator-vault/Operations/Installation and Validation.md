---
title: Installation and Validation
tags:
  - orchestrator
  - installation
  - testing
---

# Installation and Validation

## One-command installation

Open a terminal at the target project root. You need Git on `PATH`, access to GitHub, and the harness you plan to use. The launcher installs into the current directory. The three-harness menu offers **1** for Codex, **2** for OpenCode, and **3** for Claude Code.

### Linux and macOS

```sh
curl -fsSL https://raw.githubusercontent.com/vadidlava/Orquestator-MultiAgents/main/install.sh | sh
```

### Windows

```powershell
irm https://raw.githubusercontent.com/vadidlava/Orquestator-MultiAgents/main/install.ps1 | iex
```

> [!info] Published installers
> The launchers on `main` support OpenCode, Codex, and Claude Code. See [[#Validation from public URLs]] for the first release's test evidence.

Start a new Codex session and trust the project if prompted. In OpenCode, select `orchestrator`. For Claude Code, run `claude --agent orchestrator` from the project root.

## Preview and automation

Pass the harness explicitly to skip the interactive menu. These commands preview the writes from the project root.

```sh
curl -fsSL https://raw.githubusercontent.com/vadidlava/Orquestator-MultiAgents/main/install.sh | sh -s -- --harness codex --dry-run
```

```powershell
& ([scriptblock]::Create((irm 'https://raw.githubusercontent.com/vadidlava/Orquestator-MultiAgents/main/install.ps1'))) -Harness codex -DryRun
```

Use `codex`, `opencode`, or `claude-code` as supported by the launcher version. Remove `--dry-run` or `-DryRun` to apply the changes.

## Upgrades and conflicts

Run the same command and select the same harness. The launchers install the latest stable GitHub release by default. Pass `--release vX.Y.Z` or `-Release vX.Y.Z` to select a specific tag.

The preview shows the installed and target versions. The manifest at `.orquestator/<harness>.json` stores the installed version and managed file hashes. An older manifest keeps its hashes and gains a version on the next successful update. The installer reports conflicts with local edits and identifies retired files for review.

## Publishing a release

1. Set the package version in `scripts/bundles/_version.py`. The first release, `v0.1.0`, packages the manual v46 design.
2. Run the test suite and verify that the wheel and all three ZIPs report the same version.
3. After merging to `main`, create the matching Git tag on that commit, build the ZIPs from it, and attach them to the stable GitHub release.

## Source testing

From the source checkout, use an existing scratch project for CLI tests.

```sh
python3 -B -m scripts.cli init --harness codex --target /path/to/scratch-project
```

Use `codex`, `opencode`, or `claude-code`. Add `--dry-run` to preview. Run the same command again after applying and check for zero changes.

From `develop`, run the suite and build all three ZIPs.

```sh
python3 -B -m unittest discover -s scripts/tests
python3 scripts/build.py
```

The suite checks CLI and ZIP parity, reinstall and conflict behavior, option forwarding, temporary `uv` cleanup, and harness selection in non-interactive shells.

## ZIP testing and manual distribution

`python3 scripts/build.py` produces `dist/orquestator-codex.zip`, `dist/orquestator-opencode.zip`, and `dist/orquestator-claude-code.zip`. Use `--harness` to build one ZIP.

From the extracted ZIP, run the first command to preview and the second to apply.

```sh
python3 install.py --target /path/to/scratch-project
python3 install.py --target /path/to/scratch-project --apply
```

Use a separate scratch project for each harness. Shared templates with different content cause an installation conflict when two adapters target the same project. Project state lives in `PLAN.md` and `HANDOFF.md`.

## Recorded evidence

- Commit `d64d0cd` passed all 14 automated tests. On macOS, the piped shell script installed Codex interactively, and the piped PowerShell script installed OpenCode interactively. A separate scratch project was used for the PowerShell preview.
- During earlier package tests, Codex loaded its managed startup instructions and OpenCode discovered its generated agents.
- [[Inbox#Known follow-ups]] tracks release, platform, and live delegation work.

### December 19, 2026 verification

- All 14 tests passed on `develop`. The work-system validator accepted `plan-section0-pass.md` and rejected `plan-section0-no-link-fail.md` with the expected missing-link message.
- Each ZIP previewed and applied 161 changes in its scratch project, then reported zero on reinstall. Its runtime and packaging code matched local `main` at `d64d0cd`.
- On macOS, `install.sh` for Codex and `install.ps1` for OpenCode passed preview, installation, and reinstall using `uv` with a local `main` mirror at `d64d0cd`. Both scratch directory names contained spaces.
- Before release, both public URLs returned HTTP 404. GitHub showed protected `main` at `93186e7`, before the installers were merged.
- The test machine had no Windows VM in UTM, so native Windows testing remained open.

#### Startup delegation in Codex

Codex CLI 0.179.0 read `AGENTS.md`, the orchestrator prompt, and `.codex/agents/tester.toml`. Selection by name returned `unknown agent_type 'tester'`, including in a recorded session with the usual Codex configuration and a trust override for the scratch project.

In a separate run, the orchestrator supplied the installed `tester` instructions in a subagent brief. The subagent ran one read-only command.

```sh
python3 -B .agents/skills/detecting-work-system/scripts/check-work-system.py .agents/skills/detecting-work-system/scripts/fixtures/plan-section0-pass.md
```

The subagent returned exit code `0` and confirmed the OpenSpec link and the agreed `develop` workflow. Dispatch, execution, and evidence return were observed. Native role selection and full first-contact completion remained open. [Codex subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents)

#### Startup delegation in OpenCode

In another scratch project, `orchestrator` called `subagent` with the installed `tester` by name and sent a fixed read-only brief. The tester ran the same command with exit code `0`. The orchestrator returned the literal output.

```text
OK: section 0 links the work system (framework: OpenSpec); workflow states: develop=agreed version 1 approved on 2026-12-09, document=none; task work type: develop; governing workflow: develop (agreed version 1 approved on 2026-12-09)
```

The test covered startup dispatch, validator execution, and evidence return. The complete first-contact flow remained open.

### Validation from public URLs

After PR #1 merged, both URLs returned HTTP 200. The downloaded scripts matched the release branch at `d64d0cd` byte for byte. `uv` built the package from merge commit `241ee81`.

On macOS, `install.sh` for Codex and `install.ps1` for OpenCode ran with an explicit harness in separate scratch projects. PowerShell was version 7.6.11. Each preview reported 161 changes and left the directory empty. Each installation applied 161 changes, and the second application reported zero.

- **Codex**. Verified `AGENTS.md`, `.codex/orchestrator.md`, `.codex/agents/tester.toml`, `.agents/skills/briefing/SKILL.md`, and `.orquestator/codex.json`.
- **OpenCode**. Verified `.opencode/agents/orchestrator.md`, `.opencode/agents/tester.md`, `.agents/skills/briefing/SKILL.md`, and `.orquestator/opencode.json`.

Native Windows validation remains open. [PR #1](https://github.com/vadidlava/Orquestator-MultiAgents/pull/1)

### Claude Code development adapter

The ZIP installed 157 files and reported zero changes on reinstall. Claude Code 2.1.353 validated the agents and skills. Live delegation requires an authenticated session.

See [[Architecture]] for source paths and [[Inbox]] for follow-ups.
