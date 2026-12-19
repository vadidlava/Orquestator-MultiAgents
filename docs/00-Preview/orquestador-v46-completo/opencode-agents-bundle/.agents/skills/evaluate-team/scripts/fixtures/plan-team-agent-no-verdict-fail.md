# PLAN — Example — status: active
## 9. Team evaluation
   - Trigger event: first-contact — evidence: first contact with the project, no prior evaluation recorded — date: 2026-12-18
   - coder: keep — it owns implementation and its returns were used.
   - tester: improve — its description covers only verification after the coder phase.
   - reviewer: keep — it reviews the diff against the five quality criteria.
   - Improve disposition: tester — deferred — reason: description rewrite waits for user approval — trigger: next periodic evaluation
   - Team for this task: architect; coder; tester; reviewer (assigned in this order)
   - Workflow stage owners: implementation: coder; verification: tester; review: reviewer
   - Use points (architect): building the complete panorama: covered; explicit green light: covered
   - Use points (coder): implementation of the approved plan phase: covered; unit tests for the change: covered; stop-and-report on deviation: covered
   - Use points (tester): first-contact validator runs: improve — description does not name them; skill-validator runs: improve — description does not name them; mechanical checks before a gate: covered; verification after coder phase: covered; Tier 0 single build/test command: improve — description does not name it; re-verification of evidence: covered
   - Use points (reviewer): final diff review: covered; code quality review: covered; escalation of findings: covered
   | Agent | Use points | Effective tools | Restriction source | Writes | Workflow stages |
   |---|---|---|---|---|---|
   | architect | panorama, green light | read | prompt-instructed | none (read-only) | panorama |
   | coder | implementation, unit tests | read, edit | harness-enforced | src/ only | implementation |
   | tester | validator runs, verification | read, shell | harness-enforced+prompt-instructed | none (read-only) | verification |
   | reviewer | diff review, quality review | read | prompt-instructed | none (read-only) | review |
   - Next trigger: periodic evaluation after 12 delegated tasks (per-project count set with the user).
   - Sequence: the complete panorama existed and the deviation-stopping workflow gates were defined by the architect before any code was delegated.
## 10. Resumable state
   - Current task: implement the change.
   - Delegations since last periodic evaluation: 3 / trigger 12
