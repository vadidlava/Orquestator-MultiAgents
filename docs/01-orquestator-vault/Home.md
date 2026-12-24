---
title: Home
aliases:
  - Orquestator Knowledge Base
tags:
  - orchestrator
  - index
---

# Orquestator MultiAgents

This vault records design decisions, verification evidence, and open work.

## Start here

- [[Context to Resume]] summarizes the project and its current state.
- [[Inbox#Known follow-ups|Open work]] lists pending checks and findings.
- [[Feature Roadmap]] tracks future features and the evidence needed to approve implementation.

## Design and operations

- [[Installation and Validation]] covers setup, upgrades, and test evidence.
- [[Architecture]] covers the shared core, adapters, and package generation.
- [[Orchestrator Workflow]] covers roles, approvals, and task state.

## Decisions and history

- [[Decisions]] records the agreements that shaped the project.
- [[Multi-Agent System History]] traces the manual releases and their tests on real projects.
- [[Historical References]] locates the original definition and reference bundles.

## Maintenance

1. Record findings in [[Inbox]] with their context and evidence.
2. Update the relevant note when a finding is confirmed. Record any resulting design or process change in [[Decisions]].
3. Link to the relevant file or commit. Use `src/` for the maintained definitions and this vault for their context.

> [!info] Task continuity
> The active task lives in the target project's `PLAN.md`. Each `HANDOFF.md` captures a session. The vault preserves knowledge across tasks and projects.
