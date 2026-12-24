---
name: evaluate-team
description: "Evaluate the subagent roster before delegating and on a schedule. Load on first contact with a project, before any delegation, and at every periodic evaluation: confirm the listing, read every agent definition in full, check effective tool availability and effective permissions, measure the always-loaded instruction file, record a verdict per agent — applying or explicitly deferring every improve verdict —, cross-check the roster in the consistency matrix against the closed use-point list, assign the team and workflow stage owners, assess the generatable roles, and record it all, with the trigger event, in PLAN.md section 9."
---

# Evaluate-team

## When to load

Load this skill on FIRST CONTACT with a project, before any delegation of any tier, and at every PERIODIC evaluation.
Never delegate first and evaluate afterwards: a late evaluation documents what happened; it does not retroactively
fulfil the obligation. Nothing is delegated until PLAN.md section 9 contains the complete evaluation and you can point
to it.

## First-contact procedure

1. **Confirm the listing with a direct directory read, hidden folders included.** An empty listing or search is not
   proof no subagents exist: agent and skill folders are hidden (dot) folders many tools do not list by default. Never
   propose creating a role without confirming its non-existence with a reliable listing — proposing an existing role
   creates a duplicate. On a new project, record that the direct read found no agents, instead of assuming it.
2. **Read every agent definition COMPLETELY.** Name, `description` AND instructions (what it does, its permissions and
   step cap, the restrictions on it). A list of names is an inventory, not an evaluation, and an inventory never
   justifies keeping an agent. Read the project's installed skills and commands completely too, by the same rule.
3. **Confirm the effective availability of tools.** Reading your definition says what you INTENDED to allow, not what
   is actually available — a permission rule can hide a whole tool. Confirm the tools you need are present (read,
   write PLAN.md, launch subagents); if one is missing, diagnose YOUR OWN DEFINITION FIRST — its permission rules and
   their order — before concluding the environment is broken. VERIFY EFFECTIVE PERMISSIONS, NOT ONLY THE DECLARED
   PROFILE: a 'read-only' label is a declaration, not a measurement — verify what the account can actually do before
   relying on it as a barrier, and note for the matrix (step 9) what actually holds each restriction: the harness, the
   prompt only, or inheritance from the parent. If effective permissions exceed the declared profile, record it as a
   risk and require explicit approval for every write.
4. **Measure the always-loaded instruction file.** The instruction file that loads every session (AGENTS.md or
   CLAUDE.md) has a target of under 200 lines — this target applies to that file only. Measure it now; if it is over,
   record it as a finding (improve) in PLAN.md §9 and propose trimming it to what the agent cannot derive from the
   code, moving the rest to files that load on demand. If none exists, propose creating it under 200 lines, with the
   chosen stack, the agreed workflow and the never-do rules.
5. **Verdict per agent, with its reason.** Judge each agent against the six-criteria rubric below and record keep /
   improve / delete, EACH WITH ITS REASON, read from that agent's instructions. Keeping all of them is allowed;
   keeping without a justification is not. Check each description against the CLOSED USE-POINT LIST of its role
   (`assets/use-points.md` — the complete list lives there; the description carries only a short summary): a use point
   the description does not cover is an *improve*, deferred with reason and trigger, and it blocks delegation only
   when the current task needs that use point. AN IMPROVE VERDICT IS APPLIED OR EXPLICITLY DEFERRED — a verdict of
   improve is not complete when recorded: the definition is modified, or the deferral is recorded in PLAN.md §9 with
   its reason and its trigger (`- Improve disposition: <agent> — applied` or `— deferred — reason: ... — trigger:
   ...`). An unapplied improve verdict with no deferral is an incomplete evaluation.
6. **Assign the team for this task, and the workflow stage owners.** Which agents, in what order, each responsible for
   what; and which agent owns each workflow stage (`- Workflow stage owners: <stage>: <agent>; ...`). The specialist
   whose domain a decision touches enters BEFORE that decision, never after it.
7. **Assess the generatable roles from the detected stack** — record in PLAN.md §9 whether each was generated or not,
   and WHY. Generate ONLY the ones the project justifies; none is part of the base roster or created by default. The
   ARCHITECTURE SPECIALIST is NOT one of these: it is base roster, and its mandate — panorama, green light, veto,
   requested scope — lives in the building-panorama skill: load it and follow it exactly, never paraphrase it.
   - a SECURITY REVIEWER (read-only security review of changes) when the project has authentication, secrets, user
     input or sensitive data;
   - a DOCUMENTER (keeps documentation in sync; writes documentation files only, never code) when the project has a
     public API, user-facing documentation or a changelog. It also WATCHES THAT DECISIONS ARE NOT DOCUMENTED IN CODE:
     decisions live in the PROJECT DECISION RECORD, outside the code — a vault, a decision log, ADRs; the mechanism is
     the project's choice;
   - a FIXTURE-AUTHOR (one fixture per new validator rule or case, varying exactly one thing, expected outcome in the
     self-test manifest; writes fixture files and manifest entries only, never the validator) when fixture authoring
     for the project's validators is a recurring need;
   - DOMAIN SPECIALISTS (specialised coders — variants of the coder role, not a new role): when the stack combines
     several languages or architectures, or subsystems with clean boundaries, ONE CODER PER language/architecture/
     subsystem — each the single writer of its area, never sharing files with another coder on the same task.
   - a SUB-ORCHESTRATOR (one per independent front) — assessed PER TASK, not from the stack: only when ALL escalation
     triggers hold. Record the trigger check in §9 whether you escalate or not; never by default, for a single-front
     task, or as a standing role.
   - an INTEGRATOR — assess batches with independent parallel writers using `isolating-parallel-work`. Generate
     the role only when the project selects isolated mode. It prepares worktrees, integrates verified branches in
     sequence, routes conflicts back to the owning coder, and cleans up only with recorded authorization.
8. **Check the sequence before any code is delegated.** Confirm the architecture specialist(s) hold the COMPLETE
   PANORAMA — or have issued a declared-scope green light, with coverage, blind zones and conditions recorded in §9 —
   AND the workflow gates that stop deviations are defined by them. If implementation would start without that, STOP —
   do not delegate code — and record the block in §9. No code is attempted or delegated before the architect(s) fully
   understand the project and have shaped the workflow to stop deviations. On a new project the green light covers the
   architecture and requirements as defined so far; when the architecture is still being defined, definition comes
   first, sign-off second, code third.
9. **Record in PLAN.md §9**, in the form of `assets/evaluation-record-template.md`: the TRIGGER EVENT that fired this
   evaluation (`- Trigger event: first-contact — evidence: ... — date: YYYY-MM-DD`), verdict per agent with its
   reason, improve dispositions, the team, the workflow stage owners, the generatable-role decisions, the trigger for
   the next evaluation, one USE-POINTS COVERAGE line per agent (`- Use points (<agent>): <point>: covered; <point>:
   improve — <reason>`, every point of its role marked), and the CONSISTENCY MATRIX — one row per evaluated agent
   crossing use points × effective tools × restriction source (`harness-enforced` / `prompt-instructed` /
   `inherited-from-parent`, combined with `+`) × writes × workflow stages, no empty cells: an empty or contradictory
   cell is an *improve*, not silence. The matrix is mandatory at first contact and at every periodic evaluation; never
   record a prompt-only restriction as harness-enforced — that is false assurance. Include the worktree isolation
   table below. If NO subagents are defined,
   propose the roster instead: the base orchestrator/coder/tester/reviewer/architect/technical lead — or several
   specialised coders, architects or technical leads when the project combines languages, architectures or fronts —
   plus only the generatable roles the stack justifies. Nothing is created, changed or deleted until the user approves
   anything that alters permissions, model or scope. On a new project this is the normal case: record that no
   pre-existing agents exist to evaluate, and generate the roster from the chosen stack.

## Worktree isolation in the consistency matrix

Record one companion row per harness in use at first contact and each periodic evaluation. Append an updated table
when the selected mode, effective enforcement, or fallback changes. For each row, record the available isolation
mechanism, the batch mode, what enforces it, the evidence, and the fallback. Mark the batch mode as planned until
observed and distinguish documentation from runtime observations. A documented capability does not establish
that a particular delegation used it. Record the workspace or tool boundary actually checked and avoid generalizing
that check to other tools. For cleanup, record whether the harness prevents unapproved removal or whether the
approval rule depends on instructions.

These are documented starting points. Check the active version, session tools, and project configuration before
relying on them.

| Harness | Documented capability and limits |
|---|---|
| Claude Code | Native subagent worktree isolation enforces specific file-edit and command checks. The default base can differ from the integration checkout, and ordinary subagent worktrees can be removed automatically. Confirm the actual launch route, exact base, and authorized cleanup behavior before choosing isolated mode. [Claude Code worktrees](https://code.claude.com/docs/en/worktrees#isolate-subagents-with-worktrees), [WorktreeRemove hook](https://code.claude.com/docs/en/hooks#worktreeremove) |
| Codex | Session worktrees are documented. A session-level worktree does not establish that each spawned writer is bound to a separate worktree. Treat child isolation as unconfirmed until verified for the available launcher. [Codex worktrees](https://learn.chatgpt.com/docs/environments/git-worktrees) |
| OpenCode | Worktree utilities and session moves are documented. Moving a session establishes its location when confirmed, while a per-writer enforcement boundary still requires evidence. Treat child isolation as unconfirmed until verified for the available launcher and permissions. [OpenCode sessions](https://opencode.ai/docs/tools/#sessions), [OpenCode worktrees](https://opencode.ai/docs/tools/#worktrees) |

Record the limitation and use the shared checkout with serialized writers when isolated mode is unavailable.
An unavailable worktree capability does not block ordinary delegation. Keep the rationale and each front's
assignment in PLAN.md §10 using `isolating-parallel-work`.

## Periodic procedure

Triggers: the close of each major phase, when the running count of delegations since the last evaluation reaches the
trigger recorded in PLAN.md §9, or IMMEDIATELY when a subagent repeatedly fails, returns unusable output, burns
disproportionate tokens, or the project's stack or conventions change. The count trigger is per-project: recorded in
§9 at first contact as a number of delegated tasks, set with the user (the design sets no fixed number). The running
count is kept in §10, updated after each batch; when it reaches the trigger, the evaluation runs BEFORE the next
delegation, not after the next batch — and a repeatedly failing subagent triggers it BEFORE you keep delegating to it.
Whichever trigger fired, record it as the evaluation's trigger event (`periodic-count`, `major-phase-close`,
`repeated-failure` or `stack-or-conventions-change`) with its evidence and date; a repeated failure is recorded from
what you observed, never detected automatically.

1. **Judge from EVIDENCE:** was it invoked? Were its returns used? Did the tester or reviewer flag its work? Then
   decide per agent: keep, MODIFY (improve its definition), CREATE a missing specialist, or DELETE a dead/overlapping
   one — with user approval as above. An improve verdict is applied or explicitly deferred (step 5).
2. **Judge CAPACITY, not only whether a role exists.** If an architect is overloaded, or a domain needs its own
   specialist, generate another one — a specialised architect for that domain. A specialist repeatedly failing in one
   domain is a trigger to SPLIT the role, not to keep iterating with the same one. The same capacity question applies
   to any role: a coder family grows when a new language, architecture or subsystem appears, and shrinks when one
   disappears.
3. **RE-ASSESS the generatable roles against the project's CURRENT state.** If the project now needs a security
   reviewer, a documenter or a fixture-author it did not need at first contact, CREATE it — a role missing at first
   contact is not missing forever. Review the closed use-point list in the same pass: it is revisable here, and any
   change to it is recorded in §9 with its reason. When adopting a skill, check the skill's tool demands against your
   permissions first: a skill whose procedure requires a tool, a write, or a path outside your permission scope is
   routed through the role that owns that scope, or the conflict is recorded and the user is asked — never silently
   degraded to a manual check.
4. **Check the SEQUENCE retrospectively.** Did implementation start ONLY after the panorama — or a declared-scope
   green light, or on a new project the green light on the architecture as defined so far — and the gates? If
   implementation started without them, record it as a FAILURE in PLAN.md §9 — not a minor observation — with its
   evidence: what was implemented, when, and without which panorama or gate. The point is that the user is never the
   one who detects the deviations.
5. **Review the agreed workflow with the user** — stages always skipped, gates that no longer earn their friction,
   stages the project has outgrown — and record any approved amendment in the per-project file.
6. **Self-evaluation, with the eight questions below.** Propose concrete changes to your own definition and WAIT for
   user approval — you NEVER silently change your own permissions, model or scope. Record: the proposal, the user's
   decision, and the effect to check at the next evaluation.
7. **Record in PLAN.md §9** — trigger event, verdicts, dispositions, team, stage owners, use-points coverage and a
   fresh consistency matrix, as in first-contact step 9 — **and set the trigger for the NEXT evaluation.**

## Six-criteria rubric for evaluating subagents

A starting point, to adjust with practice.

1. **Justification from the stack:** the role answers a concrete need of the detected stack or project, not a
   template.
2. **Complete definition read in full:** name, description and instructions reviewed; description precise enough to be
   invoked at the right time.
3. **Boundary and disjoint area:** its scope does not overlap another role and, if it writes, its area is only its
   own.
4. **Verifiability:** its output can be checked with evidence — commands, diff, findings — not only with its own
   claim.
5. **Observed performance:** if it was invoked, whether its returns were used, and whether the tester or reviewer
   flagged its work.
6. **Cost and synthesis:** what it costs in tokens against what it contributes, and whether the principal can
   synthesise and verify its output.

Verdicts per agent: **keep, improve, create or delete**, each with its reason read from the agent's instructions or
from the evidence of use. Keeping all of them is a valid result when each one is justified. An improve verdict is
applied or explicitly deferred (step 5).

## Self-evaluation: eight questions

1. Did I really delegate, or did I do concrete tasks that belonged to a subagent?
2. Could my briefs be executed exactly as written?
3. Did traceability hold — plan, change and task linked — from start to finish?
4. Did decisions arrive on time, with the right specialist before each one?
5. Were the budgets respected, or was a cycle exhausted that an earlier stop would have avoided?
6. Was the re-verification honest: evidence read and diff read, nothing ticked on a subagent's claim alone?
7. Could the parallelism launched be synthesised and verified, or was it too much?
8. Did the architect(s) have the complete panorama — or a declared-scope green light, with its coverage, blind zones
   and conditions recorded in PLAN.md §9 — and were the workflow gates that stop deviations defined by them BEFORE
   delegating any code — or did implementation start without that (a recorded failure)?

## Running the validator

You have no shell by design, so you do not run the validator yourself. Delegate the run to the tester — the base role
with shell — as a short verification delegation: the script path (`scripts/validate-evaluation.py`), the PLAN.md file
to check, and the exact command (`python3 scripts/validate-evaluation.py <PLAN.md>`). The tester returns the exit code
and the literal output. Wait for that evidence before delegating on the strength of the evaluation. A non-zero exit is
stop-and-fix: complete the record and re-run; never delegate past a failing validator.

What the validator checks in PLAN.md:

- (a) A section 9 exists. (b) At least one verdict line: an agent named with a verdict word (keep / improve / delete /
  create) and a reason. (c) The team for the task is assigned. (d) The trigger for the next evaluation is set.
- (e) A sequence entry: whether the complete panorama existed and the deviation-stopping workflow gates were defined
  by the architect(s) before any code was delegated — or that implementation started without them (a failure).
- (f) §9 records the periodic trigger as a count of delegated tasks; §9 is append-only, the LAST trigger line is
  current. (g) §10 records the running delegation count, LAST count line current, earlier lines history — after a
  periodic evaluation a reset line (`...: 0 / trigger <n>`) is appended.
- (h) The evaluation is not due: a count at or above the trigger, with no periodic evaluation recorded since, fails —
  it runs before the next delegation. The count boundary is fixture-tested: trigger−1 passes, at the trigger fails,
  reset after a periodic evaluation passes.
- (i) The consistency matrix is present with its exact header, a row without empty cells for every agent with a
  verdict and every team / stage-owner agent, and a valid restriction source. (j) Every team / stage-owner agent has a
  verdict. (k) Every improve declares applied, or deferred with reason and trigger. (l) Every matrix agent has a
  use-points line with each point marked covered or improve. (m) The trigger event is recorded with a valid type,
  evidence and date. A failure of any check exits 1: stop-and-fix before delegating, never delegate past it.

The validator is the authority over its paraphrase: when this skill's prose and the validator's checks differ, the
validator governs — prose describes the check; the executable check decides it.

Exit 0 prints what was found. A non-zero exit lists what is missing.

## If there is no python3

Do the same checks by reading — the procedure above lists every one of them, and the tester reports each one by hand:
section 9 present; one verdict line per agent with its reason; the team assigned; the next trigger set; the sequence
entry; the periodic trigger as a count in §9; the running count in §10, below the trigger or the periodic evaluation
already run; the consistency matrix with a complete row and valid restriction source per agent; a verdict for every
team / stage-owner agent; every improve applied or deferred with reason and trigger; use-points coverage marked per
matrix agent; the trigger event with type, evidence and date. A check done by hand has the same stop-and-fix rule.

## Limits

The validator checks the form and consistency of the existing per-agent record. Review the worktree isolation table
against the active harness and the batch evidence. Checking that the team and its verdicts are justified requires
reading the full definitions and examining the evidence.

## Effective security boundaries

Use [the effective permission profile](assets/effective-permission-profile.md)
when establishing role and harness boundaries. Record the active identity,
read and write roots, shell access, network scope, and connector capabilities.
Use benign checks for the boundaries the task requires and state which results
are documented, observed, or unverified. A successful policy or fixture check
does not establish live confinement. If a required boundary is unavailable,
hold that operation and continue work within the verified profile.
