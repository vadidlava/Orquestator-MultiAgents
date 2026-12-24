# Managing-roster fixtures

- plan-current-revision-pass.md — expected: pass — the latest linked revision matches the active definition
- plan-no-approval-fail.md — expected: fail — no approval entry exists
- plan-pending-revision-fail.md — expected: fail — the latest pending entry supersedes approval
- plan-retired-role-fail.md — expected: fail — the latest retirement entry supersedes approval
- plan-missing-record-fail.md — expected: fail — the latest approval file is missing
- plan-stale-revision-fail.md — expected: fail — the active step limit exceeds the linked approved limit
- plan-fenced-link-fail.md — expected: fail — a link in a fenced example cannot supersede a pending entry
- plan-fenced-heading-fail.md — expected: fail — a heading in a fenced example cannot hide a pending entry
- plan-comment-link-fail.md — expected: fail — a link in an HTML comment cannot supersede a pending entry
- plan-indented-link-fail.md — expected: fail — a link in indented code cannot supersede a pending entry
- plan-other-section-link-fail.md — expected: fail — a level-three numbered heading closes the team section
- plan-commented-record-fail.md — expected: fail — a commented user approval line cannot supply approval evidence
- plan-reissued-revision-pass.md — expected: pass for local read-back, fail with revision 2's independently approved digest
