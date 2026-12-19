---
name: designing-workflow
description: "Adopts a work type's existing workflow, or proposes and co-designs one with the user when that type has none, and validates a workflow (mechanically and in content) before it rules. Use when a work type has no agreed workflow yet, when proposing a workflow, and when a workflow must be validated before it governs. Triggers: propose a workflow, co-design the workflow, adopt the workflow, validate the workflow, workflow ready to rule. Do not use for detecting the work-definition system or recording section 0 (that is detecting-work-system), for planning a task, or for changing an already agreed workflow without the user's approval."
---

# Designing workflow

## When to load

Load when the task's work type — `develop`, `document`, `deploy`, or
another type the project defines — has no agreed workflow yet, or when
a proposed workflow must be validated before it rules. Workflows are
agreed per work type: one type's agreement never covers another. The
state of each type is recorded in `PLAN.md` §0 by
`detecting-work-system`, in the closed vocabulary (`none` / `proposal
(pending validation/approval)` / `agreed version <n> approved on
<date>`); this skill is how a `none` or a `proposal` becomes `agreed`.

## A. Adopt or co-design the workflow

1. **If the project already follows a workflow for this type** — that of
   its work framework, one documented in the repo, or the one visible
   in previous work — adopt it and map it: each stage with its owner
   (user, orchestrator or a named role) and its approval gates. It is
   adopted as found, not redesigned in silence.
2. **If there is none, propose a draft and design it with the user.**
   The default draft ships as a base template (`templates/WORKFLOW.md`
   in both bundles): triage → explore → plan → **user approval** →
   panorama + green light → implement → test → review → report/close.
   The draft never imposes: it governs only once the user approves it.
   Until then §0 keeps the honest state (`proposal (pending
   validation/approval)`, governing workflow `none`) and no work of
   that type is delegated under it.
3. **Every agreed workflow ALWAYS includes a panorama stage** after plan
   approval and before implementation (see `building-panorama`): the
   architect's explicit green light, recorded with evidence in
   `PLAN.md` §9, is that stage's gate.
4. **The draft fixes as a minimum:** stages in order; per stage, owner,
   input and the artefact it leaves and where it lives; user approval
   gates (plan, roster, permission/model changes, risky operations,
   workflow changes); when to stop and ask; and what each report
   contains.
5. **Record it.** Once approved, the workflow is recorded in the
   per-project file — stages, owners, gates, artefacts, version and
   approval date — and §0 gains its `agreed version <n> approved on
   <date>` state line (appended; the last line per type is current).
   **No authority without its artefacts:** never declare a workflow in
   force before its files exist and have been read back against what
   was approved.
6. **A new version only when stages or gates change.** A new task, work
   item, or instance of the same flow does not create a new workflow
   definition. Every amendment requires the user's approval and raises
   the version. **After creating a role, re-cross the workflow against
   the roster:** each stage's owner exists, each new role has its
   stages, and no stage names a role that no longer exists.
7. **Review it in the periodic evaluation** with the user: stages
   always skipped, gates that add friction without catching anything,
   stages the work has outgrown.

## B. Validate the workflow before it rules

A workflow governs only after it passes BOTH validations below and the
user approves it. The orchestrator NEVER validates its own draft
alone. Both validations are pre-authorized pre-flight delegations (see
`briefing`): the mechanical run is a fixed brief, and the architect's
content validation is the fixed brief's class b — neither waits on
ordinary brief validation.

1. **Mechanical validation of the structure** — run the validator
   (below). It checks: every stage has an owner, an input and an
   artefact; every gate names who approves it; no stage names a role
   that does not exist on the roster; stages run in order; the
   validator governs over its paraphrase.
2. **Content validation by the architecture specialist** — brief the
   architect (read-only, with the workflow definition and the project
   panorama as inputs) to judge: are the stages and gates right for
   this project and this work type? Is the panorama stage present? Is
   the green-light gate present? The architect reports with evidence;
   a veto is recorded with its evidence.
3. **The orchestrator authorises both validations**, reads the evidence
   of each, and presents the workflow to the user for final approval.
   If either validation fails, the draft goes back for revision: the
   workflow does not rule, and no work of that type is delegated under
   it.
4. **Record the validation** in the workflow file itself: who validated
   it mechanically and when, who validated its content and when, and
   the user's approval date. See the header of `templates/WORKFLOW.md`.

## Running the validator

You have no shell by design; delegate the run to the tester as a fixed
brief (pre-flight class a, or c on first contact — see `briefing`):
the script path (`scripts/check-workflow.py`), the file to check, and
the exact command. The tester returns the exit code and the literal
output. A non-zero exit is stop-and-fix: correct the workflow and
re-run; never delegate past a failing validator.

- `python3 scripts/check-workflow.py <workflow-file> --roles <csv>` —
  checks the mechanical structure: stages with owner/input/artefact,
  stages numbered 1..N in order, owners on the roster (pass the
  roster, including the user, as `--roles`), and every gate naming its
  approver. Exit 0 prints `OK: ...`; a non-zero exit lists each
  failure. The §0 record itself is checked by
  `detecting-work-system`'s `check-work-system.py`.

**If there is no python3:** do the same checks by reading — the
procedure above lists every one of them, and the tester reports each
one by hand. A check done by hand has the same stop-and-fix rule as
the script.

## Evaluation

Description trigger — should fire: (1) "This project has no workflow
yet; propose one." (2) "Is this workflow ready to rule?" (validation
before it rules.) (3) "We have a development workflow but nothing for
deployments." Near-miss — must NOT fire: "Plan this task" (planning a
task is not designing a workflow; plan under the workflow already
agreed), and "Detect the work system" (that is
`detecting-work-system`). Validator fixtures (`scripts/fixtures/`, each
fail fixture varies exactly one thing from a passing case):
`workflow-pass.md` passes (`--roles orchestrator,coder,user`);
`workflow-no-owner-fail.md` (stage without owner);
`workflow-no-approver-fail.md` (gate without approver);
`workflow-unknown-role-fail.md` (stage names an unknown role).

## Limits

The validator checks form, not judgement: it cannot tell whether the
workflow fits the project or the work type. The content validation
(step B.2) is the architect's judgement, and the final approval is the
user's. The mechanical check passes a workflow whose stages are all
present but wrong; the content check exists for exactly that case.
