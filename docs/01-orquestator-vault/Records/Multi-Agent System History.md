---
title: Multi-Agent System History
aliases:
  - Orchestrator History
date: 2026-12-19
tags:
  - orchestrator
  - history
  - testing
---

# Multi-Agent System History

This note documents real-project tests of the manual releases and the resulting design changes. The completed **manual v46 release (2026-12-18)** became the basis for Orquestator MultiAgents. See [[Historical References]] for its artifacts and [[Context to Resume]] for the installable project.

## Design background

David Lara Valencia designed a system in which the main orchestrator plans, delegates operational work to specialist subagents, verifies the evidence, and reports results.

The shared design is independent of operating system, language, framework, model, provider, and harness. OpenCode, Codex CLI, and Claude Code each use their own adapter. The design artifacts are in English. Early design discussions with David took place in Spanish.

- **Base roster**. Orchestrator, coder, tester, reviewer, architect, and technical lead. Coder and architect are role families.
- **Roles David can approve**. Security reviewer, documenter, fixture author, domain specialists, and sub-orchestrator, with at most one level of sub-orchestration.
- **Manual v46 verification**. 29 hard rules in the definition, 27 per prompt, 13 skills per bundle, and 196 passing validator cases.

## Real-project tests and reports

### 1. Project with an OpenSpec-style work-definition system (November 2026)

The orchestrator missed the project's work-definition system. `specs/` was the source of truth, and each change had a proposal, design, and tasks under `changes/<name>/`. The omission broke traceability and continuity.

Two hard rules were added on November 16.

- **NEVER BYPASS THE PROJECT'S WORK-DEFINITION SYSTEM**. Find the project's skills, specifications, and plans at first contact. Read them before planning and follow the project's workflow. `PLAN.md` §0 links to the active change or task and reflects its state.
- **NEVER IMPOSE A WORKFLOW**. When a project lacks a workflow, propose or co-design one with the user. Wait for approval before proceeding.

The same update assigned code review to the reviewer, added **NEVER DO A CONCRETE TASK YOURSELF**, defined coder as a role family, and reserved sub-orchestration for roles created with approval. Parallel work requires disjoint areas, one writer per area, a justified cost, and enough capacity to combine the results. There is no fixed concurrency cap in the design.

### 2. smalltasker and the v29 first-contact postmortem (November 20–23, 2026)

`POSTMORTEM-PRIMER-CONTACTO.md` recorded a run that required code rework. The root causes were treating `AGENTS.md` as verified, relying on an incomplete architecture assessment, and leaving the workflow undecided with the user.

On November 21, the postmortem produced eleven candidate rules, A–K. An empty listing does not establish absence, and rules must be portable. David required rules drawn from a postmortem to be written for any project, with the original project's details kept in the report.

- **v30 (November 23)** moved procedures into skills and validator-backed templates. It defined architect as a role family, required a complete assessment and explicit green light before coding, and had the user and orchestrator agree on the workflow.
- **v31–v33** made architect and technical lead mandatory base roles, tasked the documenter with keeping decisions in documentation, and made the vault optional per project.

### 3. Visor FE and the declared-scope green light (November 2026)

Visor FE contributed the declared-scope green light. An architect can approve when they record coverage, blind spots, conditions, and the scope of allowed changes. The scope of knowledge and the scope of changes are recorded separately. The architect retains the right to veto changes that cannot be traced to a requirement.

### 4. Project closeout that led to v39 (December 2, 2026)

A real-project closeout report recorded nine problems. The original report stayed in the design workspace. v39 added these practices.

- Check the skill's requirements against effective permissions.
- Apply **APPEND TO PLAN.md, NEVER REWRITE** to preserve the evidence.
- Read source material before delegating and quote the relevant parts with file and line references. Give discovery its own step when needed.
- Apply plan self-conformance check 5 and require supporting artifacts before exercising authority.
- Record the periodic evaluation trigger using the delegation counter in `PLAN.md`.
- Exercise each new mechanism on the task that introduces it.
- Treat the validator as authoritative and reread the immutable core before each batch.

The overdue periodic evaluation remained open in the original project.

### 5. Real v44 first contact (December 12, 2026)

`REPORTE-ORQUESTACION-PRIMER-CONTACTO-2026-12-12.md` was shared on December 13. First contact remained incomplete. David identified the main failure as a decision by the orchestrator that prevented it from completing its own work.

| ID | Finding |
| --- | --- |
| FC-01 | Circular validation. Validating the tester's first brief required delegating to the tester. There was no bootstrap route, so the first dispatch never took place. |
| FC-02 | The orchestrator asked David to run the validators. |
| FC-03 | Effective shell, child model, and permission capabilities went unmeasured. |
| FC-04 | First contact ended without an approved workflow or a root instruction file. |
| FC-05 | The coder had to verify Tier 0, although its definition denied shell access and assigned the suite to the tester. |
| FC-06a | The evaluation validator read the oldest counter entry rather than the latest. |
| FC-06b | The work-system validator reported an agreed workflow before one existed. |
| FC-07 | The tester's description covered verification after coding and omitted its other use points. |
| FC-08 | Repository findings included tests that expected missing root files and a missing `package-lock.json`. |
| FC-09 | Brief citations resolved incorrectly for paths with hyphens or hidden directories. |

The report also recorded blank orchestrator turns with OpenAI `gpt-6.2-sol` on `high`. That finding did not account for FC-01, FC-06a, FC-06b, or FC-09.

David specified the process for fixes. List the failures first, reason through fixes using official guidance, refine the proposal point by point, then implement once he explicitly approves.

## Design response

### v45 (December 13, 2026)

- Added **ROUTE OPERATIONAL WORK BEFORE ACTING — NEVER DO IT, NEVER HAND IT TO THE USER** and moved the orchestrator's restrictions to the start of the definition. Before operational work, identify the responsible subagent and delegate. If the roster lacks a suitable role, propose a change for David to approve. Report blockers with evidence and ask the user for the decision. The total reached 29 hard rules in the definition and 27 per prompt.
- Classified work by type, such as development, documentation, or deployment. Each type gets its own agreed, validated, and approved workflow.
- Introduced a bootstrap route with a closed class of pre-authorized delegations. It covers read-only validators with exact commands, workflow content validation, and first-contact validators. It uses a fixed `briefing` brief with a capability probe. Capabilities the harness does not expose are recorded as `not measured`.
- Documented all tester use points, corrected three validators with single-mutation fixtures, and recorded the intermediate workflow state in `PLAN.md` §0. Split `adopting-work-system` into `detecting-work-system` and `designing-workflow`, bringing each bundle to 11 skills.

David reserved effort configuration for implementation. OpenCode's `permission.task` remained a candidate because it is harness-specific and a static allowlist could block newly generated roles.

### v46 (December 18, 2026)

David refined and approved seven changes.

1. Require a consistency matrix at first contact and every periodic evaluation. Compare descriptions, instructions, permissions, and use points. Label harness-enforced restrictions separately from prompt instructions. In Codex, subagents inherit the parent's sandbox and permissions.
2. Define a closed list of use points for base and generatable roles. Defer uncovered points as `improve` and block only tasks that need the missing capability.
3. Add three mechanical checks to the evaluation validator. Stop delegation if any fails.
4. Test the periodic trigger for low scope, with an event record and boundary fixtures.
5. Put `Original request (verbatim)` before `TASK` in each ordinary brief.
6. Resolve Tier 0 using FC-05 option A. The tester runs its single verification command.
7. Add user-invoked `optimizing-plan` and `saving-context-handoff` through shared skills and thin adapters. The first moves closed rows verbatim under an approved manifest to one append-only `docs/PLAN-ARCHIVE.md`, with a hash per block. This is the sole enumerated exception to the append-only rule for `PLAN.md`. The second maintains one current `HANDOFF.md` beside `PLAN.md`.

Verification recorded 857 lines and 29 hard rules in the definition. OpenCode's prompt was 907 lines and Codex's was 994, each with 27 hard rules. Each bundle had 13 skills. All 196 validator cases passed, the guide matched byte for byte, and the v45 snapshot was preserved.

## Candidates and open work at the report cutoff

- **Git worktrees for parallel coders**. The December 18 diagnosis kept it conditional and a candidate for v47 after the smoke test. It identified uneven harness support, lifecycle ownership, a single source for `PLAN.md`, and the integration procedure as open issues. David deferred a proposal.
- **Manual v46 live smoke test**. The December 18 report left David to test first contact and both user commands.
- **Skill loading by ID at Codex depth 1**. Official confirmation remained open.
- **`managing-roster`**. Validation relies on reading back the approved definition.
- **Semantic conformance**. Humans assess the truth of evidence. Mechanical checks C1–C12 verify formal conditions.
- **Effort and the delegation allowlist**. David deferred both for v45 and v46.

## Working conventions

- Keep the design harness-agnostic. Prefer shared mechanisms such as skills when available.
- Keep agent files focused on prompts. Put human-facing notes in the README or discussion.
- Put full procedures in skills. Keep roles, limits, triggers, judgment, and always-present restrictions in the definition.
- Consult official documentation and best practices before proposing rules. Report gaps and ask when documentation is missing.
- Use the term **agent evaluations**.
- For failure reports, list the findings, investigate corrections, refine the proposal point by point, and implement after David's explicit approval.
