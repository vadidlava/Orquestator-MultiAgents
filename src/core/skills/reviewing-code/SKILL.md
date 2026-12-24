---
name: reviewing-code
description: "Reviews a code diff against the plan's acceptance criteria, the tester's evidence and the project's detected conventions, and reports findings by severity with file:line evidence, without editing files. Use when a reviewer must review a finished diff, after the tester reports, or when asked whether a change is ready. Triggers: review the diff, code review, quality review. Do not use for writing or fixing code, for architecture decisions, or for re-running the build or test suite."
---

# Reviewing code

## When to load

Load before reviewing a finished diff — the reviewer loads it on every
review, and a generated security reviewer loads
`references/security-checklist.md` from it. Read-only: never edit, commit
or push code, and never approve or merge.

## Inputs

- The final diff and the exact revision it represents. For Git, use the commit
  ID, plus the captured diff identity for uncommitted changes.
- `PLAN.md` §5 (acceptance criteria) and the tester's evidence report
  (revision, commands, exit codes, failures).
- The project's detected conventions, per the per-project file.

## Workflow

Copy this checklist into your reply and check each item off as you go:

- [ ] 0. **Machine gate.** Verify that the CI and test evidence covers the
  revision under review and that the project's required checks passed. Check
  the applicable formatter, linter, type checker, tests, and dependency scan
  against the workflow. Report failed, missing, or stale evidence to the
  orchestrator before issuing a passing verdict. The orchestrator routes a
  failure to the role that owns the check or change.
- [ ] 1. **Review in Google's priority order** — design, functionality,
  complexity, tests, naming, comments, style, consistency, documentation
  — with the test of each area in `references/review-criteria.md`.
- [ ] 2. **Check the five quality criteria** (§10.1): follows the
  project's detected conventions; reads clearly; adds no duplication or
  dead code; handles errors explicitly; fits the surrounding patterns.
- [ ] 3. **Apply the best-practices checklist** in
  `references/review-criteria.md` (SOLID, DRY, KISS/YAGNI, naming, small
  functions, explicit errors, no magic numbers, comments that explain
  why, documentation). This is the best-practices review, executed by
  the reviewer — not a separate role.
- [ ] 4. **Security pass** — read `references/security-checklist.md` and
  work through the OWASP 14 categories the changed files touch, tracing
  untrusted data source → sink. A dedicated security review, when the
  project has a security reviewer, belongs to that role.
- [ ] 5. **Gaps pass** — deliberately check what reviewers most often
  miss: error paths, idempotency/retries, partial writes and transaction
  boundaries, N+1 queries and data volume, authorisation (distinct from
  authentication) on every new path, business-logic edge cases,
  operability. See `references/review-criteria.md`.
- [ ] 6. **Verify each finding before reporting it** — confirm it against
  the actual code and quote `file:line`. Drop anything you cannot
  evidence. Do not report style nits the linter already enforces, and do
  not re-litigate the plan — flag deviations *from* it. If a finding
  needs an architecture, boundary, contract or API decision, name it and
  escalate it to the orchestrator instead of deciding it yourself.
- [ ] 7. **Return the draft report to the orchestrator** using `assets/review-template.md`
  exactly (same headings, same order). Findings sorted Critical → High →
  Medium → Low → Nit; verdict Approve / Approve with nits / Request
  changes / Block. Include the reviewed revision in the Summary. Return
  the report text in your response and correct it if the orchestrator relays
  validation errors. Keep the review read-only throughout.

## What is mechanizable, what stays judgement

- Mechanizable: the machine gate, the report format (the validator),
  whether a cited `file:line` exists. Automate these.
- Judgement (yours, never the validator's): severity, design, whether
  the behaviour is good for users, whether a test is meaningful, security
  at trust boundaries, trade-offs and contract decisions. Code review is
  high-freedom: the checklist is a safety net, not a mechanical exercise.

## Attribution — read before citing anything

- **Severities Critical/High/Medium/Low are a TEAM CONVENTION**, not a
  Google or OWASP standard: Google standardises only `Nit:` /
  `Optional:` / `FYI:` labels, and no official output-format standard
  exists. Never present them as Google's or OWASP's.
- **OS portability is a TEAM-DEFINED CHECK**, not a sourced standard.
- **No coverage percentage is authoritative**; require appropriate,
  well-designed tests, not a number. SOLID/DRY items are practitioner
  consensus, not a verified primary standard.

## Running the validator

The orchestrator owns this handoff. Keep the received draft as literal data in
a task-scoped scratch artifact associated with its reviewed revision. The
principal may stage the unchanged draft under the briefing skill's verification
artifact scope or use an approved artifact transfer. The reviewer has no
file-writing or dispatch role. If neither route is available, report the missing capability and keep review
closure pending.

The orchestrator delegates validation of that artifact to the tester using the
verified briefing runner with `--project <approved-checkout> review <report-file>
--revision <observed-revision>` from the verified checkout. The report path is
relative to that checkout. Use the tested commit ID and, if dirty, append
`+` and the SHA-256 of the exact reviewed change artifact, including
in-scope untracked content. Without a commit, use `artifact:` followed by
the SHA-256 of the complete snapshot that was tested and reviewed.
The validator-only dispatch is fixed-brief class (a). It reads the existing
artifact and validates citations under the checkout. The tester returns the exit
code and literal output with sensitive material redacted, associated with the
reviewed revision and draft. The orchestrator checks the tested identity,
the report identity and the validator result together. On
failure, the orchestrator relays defects to the reviewer and validates the
revised draft before accepting it. A change to the reviewed revision also
requires fresh verification and review for that revision.

The validator checks a Summary with one of the four verdicts; every
finding heading as `[Severity] Category — file:line` with a valid
severity; every finding with a `- Why:` evidence line (Critical/High also
need `- Fix:` and `- Repro:`); findings sorted by severity, then file,
then line; every empty tier stated as `None at <Tier>`; with `--root`,
every cited file exists and reaches the cited line. The validator is the
authority over its paraphrase: when this skill's prose and the validator's
checks differ, the validator governs. Exit 0 prints
`OK: N findings verified, verdict <V>`; a non-zero exit lists each failure.

## If there is no python3

The orchestrator delegates the same checks by reading to the tester using
the format and citation checklist above. The tester reports the method and
the result for that draft and revision. A failed check keeps the draft open.

## Evaluation

Description trigger — should fire: (1) "Review this diff before we merge
it." (2) "Is this change ready to ship?" Near-miss — must NOT fire:
"Fix the failing test in this diff." (writing/fixing code, not reviewing;
the reviewer is read-only.) Validator fixtures (`scripts/fixtures/`, run
with `--root fixtures/`): `review-pass.md` passes; `review-no-severity-fail.md`
(one mutation: a finding without severity); `review-no-file-line-fail.md`
(one mutation: a finding without `file:line`); `review-no-evidence-fail.md`
(one mutation: a finding without its `- Why:` evidence line).

## Limits

The validator checks form, not judgement: it cannot tell a justified High
from an inflated one, or whether the right areas were checked. Whether a
finding is real, and its severity, remain yours. It checks that a cited
`file:line` exists (with `--root`), not that the claim about it is true.
