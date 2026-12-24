# Fixed brief (pre-flight) — <one line: what is run or validated>

<!-- Closed form for the pre-authorized pre-flight delegations declared in
     the briefing skill. Fill every field; delete nothing. A fixed brief
     does not go through brief validation (it is the bootstrap route that
     makes the first validation possible). Classes a/c must use the
     packaged typed validator entry point from the briefing skill.
     Ordinary delegations require the normal validated brief. -->

- Pre-flight class: <a | b | c> — a: a skill validator run; b: the
  architect's read-only content validation of a workflow; c: a
  first-contact validator run. The class is closed: it is never extended
  by analogy.
- Task: <run the exact command below and return its evidence | validate
  the workflow below in content and return a verdict with evidence>
- Exact command: `<trusted Python with -I -S -B and the verified run-validator.py,
  --project with the absolute approved checkout, then the validator ID and
  typed arguments, or, class b only: none>`
- File to check: <the one file the command checks, or the workflow file
  the architect validates>
- Inputs (read-only): <class b: the workflow definition and the project
  panorama, by path; classes a/c: none beyond the file to check>
- Working directory: <the directory the command runs from>
- Read-only: no edits, no network, no further delegation.
- Return: the literal output and the exit code, with sensitive material redacted and marked
  (class b: the verdict — valid or veto — with its evidence as
  file:line citations).

## Capability probe

Report what the harness actually exposes about this run; what it does
not expose is recorded as not measured, never faked and never inferred
from the declared profile.

- Effective shell/OS: <as exposed by the harness/session, or: not measured>
- Resolved model: <provider/model as exposed by the harness/session, or:
  not measured>
- Declared but not measured: <every capability that rests on a
  declaration only — permissions, model, shell — listed as declared>

## MUST NOT DO

- Do not edit, create or delete any file.
- Do not use the network.
- Do not delegate to another agent.
- Do not run any command other than the exact command above (class b:
  do not run commands at all).
- Do not fix, retry with variations, or interpret a failure: return the
  literal output and the exit code, with any redactions marked, and stop.
