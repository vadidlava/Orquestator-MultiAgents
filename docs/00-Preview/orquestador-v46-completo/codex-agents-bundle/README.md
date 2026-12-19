# Codex CLI — orchestrator (main session)

Applied 18 Dec 2026 (v46). Roster evaluation is strengthened and two user-invoked commands are added; no new hard rule (29 in the definition document, 27 in both prompts; APPEND TO PLAN.md and RECORD THE STATE are amended). (1) A consistency matrix — agent × use points × effective tools × restriction source (harness-enforced / prompt-instructed / inherited-from-parent) × writes × workflow stages — is mandatory in the evaluation record at first contact and at every periodic evaluation; an empty or contradictory cell is an improve verdict. (2) A closed use-point list per base and generatable role lives in `evaluate-team` (`assets/use-points.md`), summarised in each role's description; an uncovered use point is a deferred improve and blocks delegation only when the current task needs it. (3) `validate-evaluation.py` gains mechanical consistency checks: every team/workflow agent has a verdict and a matrix row, every improve declares applied or deferred with reason and trigger, every use point is marked covered or improve; a mechanical failure stops before delegating, semantic judgement stays human. (4) The periodic trigger event is recorded (type, evidence, date) with boundary fixtures for the count; no automatic repeated-failure detection. (5) Every ordinary brief carries the user's `Original request (verbatim)` block before TASK (marked verbatim excerpt allowed; the pre-authorized fixed brief is exempt and declares it), checked for presence by `validate-brief.py`. (6) Tier 0 resolved: the coder implements and the tester runs the brief's single build/test command and reports evidence — no reviewer, no plan; failure rises to Tier 1. (7) Two commands only the user invokes, as shared skills with thin adapters: `optimizing-plan` (in this bundle each of the two skills carries `agents/openai.yaml` with `allow_implicit_invocation: false`, invoked as `$optimizing-plan` / `$saving-context-handoff`; adapters for a project are generated on first contact by a coder briefed with the exact file list, content transcribed from the bundle) archives closed PLAN.md history verbatim into the single append-only `docs/PLAN-ARCHIVE.md` under a user-approved manifest with a hash per block, an index with pointers and IDs never renumbered — the one closed exception to append-only, never by analogy; `saving-context-handoff` writes the single current `HANDOFF.md` beside PLAN.md, read on session opening after §0/§10 (§10 governs on contradiction). The documenter writes both (generating one is proposed if none exists); the orchestrator synthesises and applies the PLAN.md replacement. The bundles now carry 13 skills, identical in both except declared adapters; twelve ship a validator (managing-roster has none). The Codex prompt goes from 970 to 994 lines and the OpenCode prompt from 888 to 907 (the Codex cut stays conservative with exact-path skill pointers). Effort stays out of the definitions and the delegation allowlist stays documented only. No live model run; the smoke test stays yours.

Applied 13 Dec 2026 (v45). Restrictions come first: one new hard rule — ROUTE OPERATIONAL WORK BEFORE ACTING — NEVER DO IT, NEVER HAND IT TO THE USER. Before any operational action the orchestrator stops and answers in order: operational work is not its own; an existing subagent that covers it gets it with its brief; if none covers it, its work is to propose creating or modifying an agent/subagent and ask the user's authorization; it never does the work itself and never asks the user to execute it — a blocked delegation is reported with its evidence and the unblocking decision is asked for, the user being asked only for decisions and authorizations. Work is classified by type before planning (develop, document, deploy, or a type the project defines) and follows the workflow agreed for that type — a project may hold several agreed workflows, each validated mechanically and by the architect and approved separately, and one type's workflow is never forced onto another. Per type the workflow state is recorded honestly in PLAN.md §0 (`none` / `proposal (pending validation/approval)` / `agreed version N approved on <date>`), never with a false `[x]`. A closed class of pre-authorized start-up delegations (skill-validator runs with an exact command, the architect's workflow content validation, the validator runs of first contact) does not pass brief validation, so the assignment brief validation depends on can always be sent; the fixed-form assignment ships as `briefing/assets/fixed-brief-template.md`. The tester is described for every point of use. `adopting-work-system` is split into `detecting-work-system` (detect, classify, record) and `designing-workflow` (adopt, co-design, validate — with its own `scripts/check-workflow.py`): the bundles now carry 11 skills, identical in both. Hard rules: 29 in the definition document, 27 in both prompts. The Codex orchestrator prompt goes from 939 to 970 lines and the OpenCode prompt from 860 to 888 (the Codex cut stays conservative with exact-path skill pointers). The delegation allowlist (`permission.task`) is documented as a future candidate and implemented in no agent file. No live model run; the smoke test stays yours.

Applied 11 Dec 2026 (v44). The state the orchestrator previously left unrecorded is now registered: first contact is recorded in PLAN.md §0 with its date/time, the definition version and the four detections checked with their evidence, and the task state is recorded in §10 (pending | in progress | blocked | done, with date/time and next step), updated by appending a new Task state: line — the last one is current, the previous one is never rewritten. On opening a session the orchestrator reads §0 and §10 before anything else and tells you when first contact happened and whether a task is pending, in progress or blocked. One new hard rule: RECORD THE STATE, READ IT ON OPENING — without a record, first contact is not done and nothing is delegated as if the state were known. Mechanical checks C10–C12 verify both records. Hard rules: 28 in the definition document, 26 in both prompts. The Codex orchestrator prompt goes from 925 to 939 lines and the OpenCode prompt from 846 to 860 (the rule's title in the core checklist, its full text with the hard rules, and one session-opening trigger line; the core does not grow in substance, and the Codex cut stays conservative with exact-path skill pointers). No live model run; the smoke test stays yours.

Applied 9 Dec 2026 (v43). The procedure leaves the always-loaded prompts and moves into seven new skills — `reviewing-code`, `adopting-work-system`, `building-panorama`, `escalating-fronts`, `managing-roster`, `authoring-fixtures`, `following-language-guide` — so the bundles now carry 10 skills, identical in both bundles. The Codex orchestrator prompt goes from 958 to 925 lines and the OpenCode prompt from 1,033 to 846 (the Codex cut is conservative: a depth-1 worker cannot be assumed to load a skill by name, so Codex pointers name the skill by its exact path and instruct the worker to read the file directly). One new hard rule: VALIDATE A WORKFLOW BEFORE IT RULES — a workflow governs only after mechanical validation of its structure, content validation by the architect, and the user's approval; the orchestrator never validates its own draft alone. Hard rules: 27 in the definition document, 25 in both prompts. The reviewer and the architect keep only identity, limits, inputs and gate: their procedure now lives in `reviewing-code` and `building-panorama`. The best-practices review is a checklist inside `reviewing-code`, executed by the reviewer — not a role. `evaluate-team` step 7 now points to `building-panorama` instead of paraphrasing the architect's mandate.

Applied 9 Dec 2026 (v42). Now also: the architect and the technical lead ship as generic base definitions (`.codex/agents/architect.toml`, `.codex/agents/technical-lead.toml`) — first contact specialises them into families and creates instances per project, after your approval. A default draft workflow ships as `templates/WORKFLOW.md` — the starting draft the orchestrator proposes and co-designs with you, never an imposed workflow. The self-conformance validator now also checks that every §5 criterion covers §4 steps (`covers: 4.1, 4.2`) and, when a framework is detected, that every §4 step carries its `change: <slug> task: <slug>`. The orchestrator states the definition version (v42) in its first message, and the version is recorded in the PLAN.md template and in a plain `VERSION` file.

Applied 30 Nov 2026 (v38 — Codex adapter correction only). No design
rule changes, no new hard rule: 25 in the definition document, 23 in
both prompts. The OpenCode prompt is byte-unchanged from v37.

## What was wrong in v37, and what v38 fixes

v37 shipped the orchestrator as `.codex/agents/orchestrator.toml`.
That file can never work as the orchestrator: in Codex a
`.codex/agents/*.toml` file defines only a *spawnable subagent*
(name + description + developer_instructions). There is no way to
load a TOML file as the main session, and as a depth-1 child the
"orchestrator" could not have delegated at all — the default depth
limit lets the main session spawn workers, not workers spawn workers.
The TOML itself parsed fine; the architecture was the bug, latent
since the Codex adapter was created.

v38 corrects the adapter: the orchestrator is the main session.
Its prompt lives in `.codex/orchestrator.md` and the project's
`AGENTS.md` tells the session to read that file in full before any
task. The worker roles ship as TOML files, which is what TOML files
are for.

## Install

Copy the whole bundle to your project root:

- `AGENTS.md` — short instruction file. If the project already has
  one, MERGE: keep the project's own rules and add the orchestrator
  lines from this template; do not blindly overwrite project rules.
- `.codex/orchestrator.md` — the full orchestrator prompt (read on
  demand through `AGENTS.md`, not loaded through the `AGENTS.md`
  chain, so its size is not bounded by the 32,768-byte project-doc
  limit that applies to `AGENTS.md` itself).
- `.codex/agents/coder.toml`, `tester.toml`, `reviewer.toml`, `architect.toml`, `technical-lead.toml` — the
  five worker roles, ready to spawn by name. No model is pinned:
  each inherits the session model.
- `.codex/config.toml` — `[agents] max_concurrent_threads_per_session
  = 6` (the current multi-agent key). No depth setting: the default
  depth limit (1) is correct — the main session is depth 0, workers
  depth 1, workers never spawn.
- `.agents/skills/` — the thirteen skills (`briefing`, `verify-report`,
  `evaluate-team`, `reviewing-code`, `detecting-work-system`,
  `designing-workflow`, `building-panorama`,
  `escalating-fronts`, `managing-roster`, `authoring-fixtures`,
  `following-language-guide`, `optimizing-plan`,
  `saving-context-handoff`), identical in both bundles except the declared
  Codex adapters (`agents/openai.yaml` in the two user-invoked skills).
- `templates/` — `PLAN.md`, `PROJECT.md`, `EVALUATION.md`, `WORKFLOW.md` (default draft workflow).

Trust the project when Codex asks (interactive trust prompt; for
non-interactive runs, `codex exec --trust` on 0.169+): project
`.codex/` layers only load for a trusted project.

## The roster

The base roster is six roles: orchestrator + coder + tester +
reviewer + architect + technical lead. The orchestrator is the main
session; coder, tester, reviewer, architect and technical lead ship in this bundle as generic base definitions. On first contact the orchestrator analyses the project and specialises the architect and the technical lead into families per domain/area, creating instances per project, after your approval. The
architect builds the complete panorama of the project and its
explicit green light, recorded with evidence in PLAN.md section 9,
is the gate before any code is delegated; the technical lead
evaluates each task and proposes who it is assigned to. An agent
created in one session can only be invoked by name in a later
prompt, not in the same turn it was created.

## Two honest limitations of this harness

- **Depth.** A sub-orchestrator is a depth-1 worker and cannot spawn
  workers of its own. It plans its front, writes its front's briefs
  and synthesises its front's returns; the principal spawns the
  front's workers and routes their returns to it. This is an adapter
  limitation, not a design change: one principal, one escalation
  level, no second principal.
- **Sandbox.** Workers inherit the session's sandbox and approval
  policy. A custom agent file cannot override `sandbox_mode` or
  `approval_policy`, so read-only roles (reviewer, architect) are
  read-only by INSTRUCTION in their definitions, not by harness
  enforcement. Set the sandbox and approval controls on the parent
  session.

## How to verify it works

- `/skills` lists `briefing`, `verify-report` and `evaluate-team`.
- Ask for a small Tier 2 task: the main session must state the
  first-contact steps, write `PLAN.md`, wait for your approval, then
  spawn `coder`, `tester` and `reviewer` by name and close with a
  report. If it instead offers to spawn an "orchestrator" agent, the
  bundle was not installed as above.
