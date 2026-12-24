---
title: Orchestrator Security Audit
date: 2026-12-22
status: recorded
tags:
  - orchestrator
  - security
  - audit
---

# Orchestrator Security Audit

The read-only audit found three high risks and four medium findings in the maintained Orquestator MultiAgents definitions and their public distribution path. The priority is to enforce role boundaries before using the system with credentials, connectors or sensitive repositories. The [[Audit Remediation Plan]] records the proposed corrections and acceptance checks.

## Scope and evidence

The audit covered the orchestrator, the five base subagents, and the generated-role procedures for Codex, OpenCode and Claude Code. The reviewed working tree was based on commit `4df949b` and included the local worktree and roster changes. Repository evidence below refers to the working tree at the time of review. The design and operating history came from [[Architecture]], [[Orchestrator Workflow]], [[Decisions]], [[Multi-Agent System History]], and [[Installation and Validation]].

The existing suite ran in a temporary source copy on Python 3.14.4. Twenty tests passed and two PowerShell cases were skipped. A scoped scan of 248 text files found zero matches for the credential patterns checked. No end-to-end live harness or native Windows run was part of this audit. The vault records successful named tester dispatch in OpenCode, an outstanding native tester selection check in Codex, and outstanding live delegation in Claude Code. See [[Inbox#Known follow-ups]] and [[Installation and Validation#December 19, 2026 verification]].

## High risks

### H1. Role restrictions depend on the effective harness configuration

Codex workers inherit the session sandbox. The OpenCode tester denies the editing action but retains shell execution. The Claude Code orchestrator keeps editing and shell tools in its tool pool, with write and execution limits stated in its instructions. The worktree procedure verifies checkout placement. Filesystem, network, credentials and connector access require independent boundaries. Evidence: `src/adapters/codex/files/harness/orchestrator.md:70`, `src/adapters/opencode/files/harness/agents/tester.md:5`, and `src/adapters/claude-code/orchestrator/tool-scope.md:6`.

### H2. Role approval depends on a record the orchestrator can write

`managing-roster` requires user approval and checks that the active file matches the approved snapshot. The validator checks for a dated reference and matching content. The human decision still depends on an independent source for changes that grant privileges and for sensitive operations. Evidence: `src/core/skills/managing-roster/SKILL.md:31` and `scripts/validators/managing-roster/check-roster.py:72`.

### H3. The public installation path executes downloaded code before verifying provenance

The documented `curl` and `irm` commands load an executable launcher from `main`. If `uv` is unavailable, the launcher downloads and runs its bootstrap. The release option selects the Orquestator package tag. Installed-file hashes support upgrades after the launcher has already started. Evidence: `README.md:9`, `install.sh:93`, and `install.ps1:42`. The current workflow is described in [[Installation and Validation#One-command installation]].

## Medium findings

### M1. Untrusted context and fixed briefs rely on prompt discipline

Both orchestrator prompts classify repository files, web content, skill files and tool results as untrusted data. A fixed-brief form check occurs after first dispatch. Briefs and handoffs can preserve verbatim content. Provenance and redaction rules for that material and an independent pre-execution check for fixed validator requests remain gaps. Evidence: `src/core/orchestrator.md:867`, `src/core/skills/briefing/SKILL.md:121`, and `src/core/skills/saving-context-handoff/SKILL.md:41`.

### M2. Review report validation conflicts with delegation ownership

The code-review skill asks the reviewer to delegate report validation to the tester. The principal owns delegation and ordinary subagents cannot dispatch other agents. The report can stall between review and closure. Evidence: `src/core/skills/reviewing-code/SKILL.md:81` and `src/core/orchestrator.md:841`.

### M3. Packaging tests do not establish live orchestration behavior

The reviewer expects CI evidence, while the documented release workflow relies on manual checks. The full first-contact flow and some native role selections remain open in the vault. A passing package install establishes file delivery. Harness execution needs separate evidence. Evidence: `src/core/skills/reviewing-code/SKILL.md:24`, [[Installation and Validation#Publishing a release]], and [[Inbox#Known follow-ups]].

### M4. The declared minimum Python version is outside security support

`requires-python = ">=3.9"` admits Python 3.9 and 3.10, which had reached end of life at the audit date. Evidence: `pyproject.toml:9`. [Python support schedule](https://devguide.python.org/versions/)

## Remediation proposal

The linked [[Audit Remediation Plan]] proposes enforceable role permissions, independent approvals, a working review handoff, reproducible engineering and release checks, and verified downloads from GitHub. The proposals are pending approval for implementation. [OWASP AI Agent and MCP Security](https://owasp.github.io/DevSecOpsGuideline/2-Process/2-2-Develop/2-2-5-AI-Agent-and-MCP-Security/) · [NIST Secure Software Development Framework](https://csrc.nist.gov/pubs/sp/800/218/final)
