---
title: Context to Resume
date: 2026-12-19
tags:
  - orchestrator
  - continuity
---

# Context to Resume

## Project

Orquestator MultiAgents packages a multi-agent system for development harnesses. `src/` contains the maintained definitions, roles, skills, and validators. `src/core/` is shared, and `src/adapters/` integrates OpenCode, Codex, and Claude Code. Git preserves the definition history. See [[Architecture]] and [[Historical References]].

The manual v46 release was the basis for the installable project. [[Multi-Agent System History]] records its real-project tests and design changes.

## Repository

- **Remote**. Protected `main` contains the first release from [PR #1](https://github.com/vadidlava/Orquestator-MultiAgents/pull/1).
- **Local `main`**. Last synchronized with `origin/main` at `241ee81`. It contains the CLI, installers, and public README. Personal harness configuration stays outside the distribution.
- **`develop`**. Contains tests, the vault, contributor guidance, and historical references. Run `git status --short --branch` to check the working copy.

## Installation and validation

The public launchers pass the selected harness to `orquestator init`. They reuse `uv` or obtain a temporary copy. The CLI and ZIPs share the installer. See [[Installation and Validation]] and [[Decisions]].

The first release passed 14 tests. On macOS, each public installer applied 161 changes and reported zero on reinstall. OpenCode completed a startup delegation to the installed `tester`. In Codex, direct selection by name remains open, although a subagent returned evidence with the role instructions supplied in its brief. Native Windows validation and live Claude Code delegation remain open. See [[Inbox#Known follow-ups]].

## GitHub in Codex

The official GitHub MCP inspected branches and opened PR #1. Git published the release branch with keychain credentials.

## Resuming work

Check the current local and remote Git state. Use [[Home]] as the vault index. Review the diff against the base branch before opening a PR.
