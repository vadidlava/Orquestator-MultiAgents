---
name: detecting-work-system
description: Detects the project's work-definition system on first contact, adopts it, classifies the task's work type, and records in PLAN.md section 0 the workflow state per work type and the workflow governing the task. Use on first contact with a project, before any delegation. Triggers: first contact, detect the work system, adopt the work system, classify the work type, record the workflow state. Do not use for planning a task, for evaluating the roster, or for designing a missing workflow (that is designing-workflow).
---

# Detecting work-system

## When to load

Load on FIRST CONTACT with a project, before any delegation of any tier.
Detect the work-definition system, classify the task's work type, and
record both — plus each work type's workflow state — in `PLAN.md` §0,
in the first-contact record (dated, with the definition version and the
stack, work-definition system, team evaluated and workflow detections
each recorded with its evidence — the workflow detection honestly, by
its state in step B.2). A work type with no agreed workflow is handed
to `designing-workflow`; this skill records the honest state meanwhile.

## A. Detect the work-definition system

1. **Read the signals.** Framework folders and configuration, the skill
   and command folders of each harness present, and work artefacts
   already generated. Each skill or command detected is read **in
   full**, with the same rigour as an agent definition; confirm absence
   with a direct directory read, hidden folders included.
2. **Inventory the work in progress.** For each active unit, read its
   proposal and design and the real state of its tasks (done and
   pending); skim the archived history for decisions already taken.
3. **Never a parallel definition of the work.** If the system exists,
   `PLAN.md` does not duplicate its proposal, design or tasks: §0 links
   to the active unit, mirrors its task state, and adds only what the
   system does not cover (team evaluation, resumable state, learning,
   quality gate).
4. **Explicit traceability.** Each brief and each `PLAN.md` §4 step
   cites its framework change and task; the two states stay mirrored,
   and a disagreement is reported.
5. **New work enters through the system.** If a task has no active
   unit, one is first created through the system's own flow — delegated
   and approved like any work — or the user's explicit decision to work
   outside it for this task is recorded. Working outside it in silence
   is the failure this procedure exists to prevent.
6. **Resumption from the system's state.** On resuming, the active
   unit's folder and its task state are re-read first; if that state
   and `PLAN.md` disagree, the system's artefacts govern and `PLAN.md`
   is reconciled before delegating.
7. **On a new project there is no system to detect.** Propose a
   work-definition system and design it together with the user, never
   imposing it; until the user approves one, `PLAN.md` is the work
   definition (recorded in §0).

## B. Classify the work type and record the workflow state

Workflows are agreed **per work type** — `develop`, `document`,
`deploy`, or another type the project defines. A project may have an
agreed workflow for one type and none for another; one type's agreement
never covers another.

1. **Classify the task's work type** and record it in §0 (`Task work
   type: <type>`), with the workflow governing the task (`Workflow
   governing this task: <type>`, or `none` while no agreed workflow
   governs it yet).
2. **Record every type's state in §0, in the closed vocabulary** — one
   line per type: `Workflow state (<type>): none` · `Workflow state
   (<type>): proposal (pending validation/approval)` · `Workflow state
   (<type>): agreed version <n> approved on <date>`. No other wording:
   an unapproved workflow is a proposal, never an agreement, and the
   intermediate state is recorded honestly — a proposal or a `none` is
   never dressed as agreed, and never marked `[x]` in the first-contact
   record. §0 is append-only: when a state changes, the new line is
   appended and the last line per type is the current one.
3. **If the task's type has an agreed workflow, follow it** (see
   `designing-workflow` for how it was adopted or agreed). If it has
   none, §0 keeps the honest state — `proposal (pending
   validation/approval)` or `none`, governing workflow `none` — and no
   work of that type is delegated under a workflow until
   `designing-workflow` has proposed, validated and got one approved.

## Running the validator

You have no shell by design; delegate the run to the tester as a fixed
brief (pre-flight class a, or c on first contact — see `briefing`):
the script path (`scripts/check-work-system.py`), the file to check,
and the exact command. The tester returns the exit code and the
literal output. A non-zero exit is stop-and-fix: correct the record
and re-run; never delegate past a failing validator.

- `python3 scripts/check-work-system.py <PLAN.md>` — checks §0: the
  detected framework is named and, when one is detected, an active
  change/unit is linked; the workflow state is declared per work type
  in the closed vocabulary (`none` / `proposal (pending
  validation/approval)` / `agreed version <n> approved on <date>` —
  agreed without its date fails); the task work type and the governing
  workflow are recorded, and a governing workflow cited by type is
  among the agreed states (`none` passes as the honest intermediate).
  The OK message repeats the states actually found; it never assumes
  an agreed workflow. The validator governs over its paraphrase.

**If there is no python3:** do the same checks by reading — the
procedure above lists every one of them, and the tester reports each
one by hand. A check done by hand has the same stop-and-fix rule as
the script.

## Evaluation

Description trigger — should fire: (1) "We are starting on a new
project — what is the first thing to do?" (first contact, before any
delegation). (2) "What work system does this project follow?" (3) "Is
there an agreed workflow for this kind of task?" Near-miss — must NOT
fire: "Plan this task" (planning a task is not detecting a work
system; plan under the workflow already agreed), and "Propose a
workflow" (that is `designing-workflow`). Validator fixtures
(`scripts/fixtures/`, each fail fixture varies exactly one thing from a
passing case): `plan-section0-pass.md` passes (agreed, with date);
`plan-workflow-proposal-pass.md` passes as a proposal and its OK says
so; `plan-section0-no-link-fail.md` (no change linked);
`plan-no-workflow-state-fail.md` (no state line);
`plan-workflow-unapproved-fail.md` (agreed, no approval date);
`plan-governing-not-agreed-fail.md` (governing workflow not among the
agreed).

## Limits

The validator checks form, not judgement: it cannot tell whether the
detected system is the right one, whether the task's work type is
classified correctly, or whether an agreed workflow fits the project.
Those judgements are the orchestrator's, the architect's and the
user's.
