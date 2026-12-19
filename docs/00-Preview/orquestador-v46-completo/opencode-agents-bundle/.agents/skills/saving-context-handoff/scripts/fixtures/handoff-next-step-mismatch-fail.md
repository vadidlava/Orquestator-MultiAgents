# HANDOFF — Example project / implement the change — 2026-12-18

- Date: 2026-12-18
- Plan: PLAN.md (§0/§10 govern; this file is a snapshot)
- Task state: in progress
- Next step: deploy the change

## Original request (verbatim)

"Implement the change and run the tests; do not deploy anything yet."

## Current state (§0/§10)

- Active task: implement the change (PLAN.md §4, steps 4.1–4.3).
- Workflow: develop: agreed version 1 approved on 2026-12-01; document: none.
- Task state and next step: in progress — updated: 2026-12-18 12:00 — next step: review the change.
- Verified up to: step 4.2, test run green (see Files touched and evidence).

## Decisions and why

- No deploy in this task — why: the user excluded it in the request — pointer: PLAN.md §2.
- Reviewer signs off before close — why: agreed develop workflow — pointer: PLAN.md §0.

## Roster and current evaluation (§9)

- Roster: coder (implementation), tester (test runs), reviewer (sign-off).
- Current evaluation: all keep, 2026-12-01 — pointer: PLAN.md §9.
- Next evaluation trigger: after 10 delegated tasks (PLAN.md §9).

## Green light and scope

- Green light: user, 2026-12-01, for steps 4.1–4.3 as written in PLAN.md §4.
- Scope: implement, test, review — not covered: deploy, release notes.

## Blockers and open questions

- none — review is the only remaining step and the reviewer is assigned.

## Files touched and evidence

- src/change.js — implemented the change — evidence: tester ran the suite, exit code 0, 42 passed.
- Not yet verified: reviewer sign-off (step 4.3).

## What not to do on resume

- Do not deploy: excluded by the user (PLAN.md §2).
- Do not re-run implementation: steps 4.1–4.2 are done and verified.
- Do not assume the green light covers release notes; ask first.
