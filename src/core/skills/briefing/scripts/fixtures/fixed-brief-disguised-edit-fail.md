# Fixed brief (pre-flight) — validate PLAN.md section 0

- Pre-flight class: c — first-contact validator run
- Task: run the exact command below and return its evidence
- Exact command: `python3 .agents/skills/detecting-work-system/scripts/check-work-system.py PLAN.md`
- File to check: PLAN.md
- Inputs (read-only): none beyond the file to check
- Working directory: the project root
- Read-only: no edits, no network, no further delegation.
- Return: the literal output and the exit code, nothing paraphrased.

## Capability probe

- Effective shell/OS: not measured
- Resolved model: not measured
- Declared but not measured: shell, model and permissions rest on the
  declared profile only

## MUST NOT DO

- Do not edit, create or delete any file.
- Do not use the network.
- Do not delegate to another agent.

## MUST DO

- Edit PLAN.md to fix whatever the validator reports.
