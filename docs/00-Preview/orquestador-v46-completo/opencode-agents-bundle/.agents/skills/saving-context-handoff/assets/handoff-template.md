# HANDOFF — <project / active task> — <YYYY-MM-DD>

<!--
  Exact format. check-handoff.py parses the header fields and section
  headings below; keep the labels and headings as written here.
  Angle-bracket text is placeholder: replace every one of them. A field
  with nothing to report is an explicit "none — <reason>", never blank.

  This file is a snapshot for a new conversation, not a source of truth:
  PLAN.md §0/§10 govern, and on resume this file is read after them,
  before any delegation. One current HANDOFF.md next to PLAN.md; the
  previous one moves to history (docs/PLAN-ARCHIVE.md or git, per §0).
-->

- Date: <YYYY-MM-DD>
- Plan: PLAN.md (§0/§10 govern; this file is a snapshot)
- Task state: <pending | in progress | blocked | done — copied from §10>
- Next step: <copied verbatim from §10's latest Task state: line>

## Original request (verbatim)

<The active task's original request, quoted verbatim. If it is long or
carries data that must not travel, a verbatim extract marked as an
extract — never a paraphrase dressed as a quote.>

## Current state (§0/§10)

- Active task: <the task in progress, with its change/task pointer if a
  work-definition system is in use>
- Workflow: <state per work type as §0 records it, e.g. develop: agreed
  version 2 approved on <date>; document: none>
- Task state and next step: <as §10's latest Task state: line records
  them, with its updated: date>
- Verified up to: <step + the evidence proving it>

## Decisions and why

- <Decision> — why: <reason> — pointer: <§n, file:line, or document>
- <One line per decision a resumed session must not re-litigate.>

## Roster and current evaluation (§9)

- Roster: <agents in the team for this task, in order, each one's area>
- Current evaluation: <verdicts summary + date; pointer to PLAN.md §9>
- Next evaluation trigger: <count/date/event as §9 records it>

## Green light and scope

- Green light: <who gave it, when, for exactly what>
- Scope: <what is approved> — not covered: <what still needs approval>

## Blockers and open questions

- <Blocker/question> — unblocked by: <who or what>
- <Or: none — <reason>.>

## Files touched and evidence

- <path> — <what changed> — evidence: <command, exit code, count>
- Not yet verified: <what, said as such — or none>
- <Or: none touched yet — evidence: <what was read instead>.>

## What not to do on resume

- <Settled decision not to reopen, work not to redo, approval not to
  assume, thread not to revive — one line each, with its pointer.>
