---
title: Orchestrator Workflow
tags:
  - orchestrator
  - workflow
---

# Orchestrator Workflow

## First contact

The orchestrator identifies the stack and the project's work-definition system, evaluates the team, and records the workflow state. It adopts an agreed workflow or proposes one for the user's approval. `PLAN.md` §0 records the evidence.

## From request to verification

1. Classify the task by size, risk, and familiarity. Small changes use a narrower workflow. Work that spans subsystems or sessions, or carries material risk, requires `PLAN.md` and approval before implementation.
2. The architect checks the context and gives an explicit green light for the relevant scope before any coding is delegated.
3. The orchestrator delegates through scoped briefs. The technical lead helps select a role, the coder implements, the tester runs checks, and the reviewer examines changes when the task tier calls for a review.
4. The orchestrator checks the evidence against acceptance criteria and records the state and next step in `PLAN.md` §10.

## Continuity and archiving

- `PLAN.md` records the scope, evidence, evaluation, and task state in the target project.
- `HANDOFF.md` captures a session summary when the user invokes the handoff command. On resume, `PLAN.md` §10 governs if the records disagree.
- The user invokes `optimizing-plan` to archive closed rows in `docs/PLAN-ARCHIVE.md`.

See [[Architecture]] for the source of the agent instructions and approval gates.
