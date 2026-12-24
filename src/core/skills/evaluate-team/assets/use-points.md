# Closed use-point list per role

The use points of a role are the points in the flow where the role is
invoked. This is the CLOSED list the evaluation checks against: at first
contact and at every periodic evaluation, each agent's description and
instructions must cover every use point of its role, or the uncovered
point is recorded as *improve* in PLAN.md §9 (see
`evaluation-record-template.md` for the record form).

Rules of the list:

- The complete list lives here, in this asset. A role's `description`
  carries only a short summary of its use points — enough to be invoked
  at the right time, never the whole list.
- An uncovered use point is an *improve* verdict, deferred with its
  reason and trigger recorded. It blocks delegation only when the
  current task needs that use point; otherwise work proceeds and the
  deferral stands until its trigger.
- The list is closed but revisable: it is reviewed at every periodic
  evaluation, and any change to it is recorded in PLAN.md §9 with its
  reason. A use point is never added or dropped silently, and never
  invented for a role whose definition does not have it.
- A specialised instance of a role (a coder per language, an architect
  per domain) inherits its role's use points, scoped to its area.

## Base roles

### orchestrator
- first-contact roster evaluation
- periodic roster evaluation
- planning and PLAN.md ownership
- workflow proposal and co-design with the user
- work-definition system detection and linking
- delegation with briefs
- re-verification of evidence before ticking
- roster management with user approval
- escalation assessment for sub-orchestrators
- self-evaluation

### coder
- implementation of the approved plan phase as sole writer of its files
- unit tests written or updated for the change
- stop-and-report on plan deviation or area overlap

### tester
- first-contact validator runs
- skill-validator runs
- mechanical checks before a gate
- verification after coder phase
- Tier 0 single build/test command
- re-verification of evidence

### reviewer
- final diff review against the plan's acceptance criteria and the
  tester's evidence, after the tester
- code quality review of the diff
- escalation of architecture or security findings it must not decide

### architect
- building the complete panorama of the project
- explicit green light (or declared-scope green light) before code
- deviation-stopping workflow gates defined with the panorama
- preventive veto at the design stage
- deviation check of what was implemented against the architecture
- proposing changes and definitions together with the user

### technical-lead
- evaluating a task and proposing who it is assigned to
- checking whether a suitable subagent exists, or proposing a new one
- flagging a boundary that needs the architect before the decision

## Generatable roles

Generated only when the project justifies them; never part of the base
roster, never created by default.

### security (security reviewer)
- read-only security review of a change

### documenter
- keeping the documentation in sync with the change
- maintaining the public API documentation and the changelog
- watching that decisions are recorded in the project decision record,
  never documented in code or comments

### fixture-author
- authoring one fixture per new validator rule or case, varying exactly
  one thing from a passing case
- recording each fixture's expected outcome in the self-test manifest

### domain-specialist (specialised coder)
- implementation of the approved plan phase inside its language,
  architecture or subsystem area, as that area's sole writer
- unit tests written or updated for the change in its area
- stop-and-report on plan deviation or area overlap

### integrator
- creating and preparing assigned worktrees from the recorded base
- integrating verified branches sequentially
- returning conflicts to the owning coder
- cleaning up after integration or authorized discard with recorded cleanup authorization

### sub-orchestrator
- orchestrating one independent front for one task
- delegating to workers only inside its front
- closing the front and returning its evidence pack
