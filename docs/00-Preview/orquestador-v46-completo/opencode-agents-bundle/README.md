# OpenCode Bundle — 6 base roles (6 agent files, no planner)

Applied 18 Dec 2026 (v46). Roster evaluation is strengthened and two user-invoked commands are added; no new hard rule (29 in the definition document, 27 in both prompts; APPEND TO PLAN.md and RECORD THE STATE are amended). (1) A consistency matrix — agent × use points × effective tools × restriction source (harness-enforced / prompt-instructed / inherited-from-parent) × writes × workflow stages — is mandatory in the evaluation record at first contact and at every periodic evaluation; an empty or contradictory cell is an improve verdict. (2) A closed use-point list per base and generatable role lives in `evaluate-team` (`assets/use-points.md`), summarised in each role's description; an uncovered use point is a deferred improve and blocks delegation only when the current task needs it. (3) `validate-evaluation.py` gains mechanical consistency checks: every team/workflow agent has a verdict and a matrix row, every improve declares applied or deferred with reason and trigger, every use point is marked covered or improve; a mechanical failure stops before delegating, semantic judgement stays human. (4) The periodic trigger event is recorded (type, evidence, date) with boundary fixtures for the count; no automatic repeated-failure detection. (5) Every ordinary brief carries the user's `Original request (verbatim)` block before TASK (marked verbatim excerpt allowed; the pre-authorized fixed brief is exempt and declares it), checked for presence by `validate-brief.py`. (6) Tier 0 resolved: the coder implements and the tester runs the brief's single build/test command and reports evidence — no reviewer, no plan; failure rises to Tier 1. (7) Two commands only the user invokes, as shared skills with thin adapters: `optimizing-plan` (this bundle ships `.opencode/commands/optimizing-plan.md` and `.opencode/commands/saving-context-handoff.md`, fine files that instruct loading the skill; adapters for a project are generated on first contact by a coder briefed with the exact file list, content transcribed from the bundle) archives closed PLAN.md history verbatim into the single append-only `docs/PLAN-ARCHIVE.md` under a user-approved manifest with a hash per block, an index with pointers and IDs never renumbered — the one closed exception to append-only, never by analogy; `saving-context-handoff` writes the single current `HANDOFF.md` beside PLAN.md, read on session opening after §0/§10 (§10 governs on contradiction). The documenter writes both (generating one is proposed if none exists); the orchestrator synthesises and applies the PLAN.md replacement. The bundles now carry 13 skills, identical in both except declared adapters; twelve ship a validator (managing-roster has none). The OpenCode prompt goes from 888 to 907 lines and the Codex prompt from 970 to 994. Effort stays out of the definitions and the delegation allowlist stays documented only. No live model run; the smoke test stays yours.

Applied 13 Dec 2026 (v45). Restrictions come first: one new hard rule — ROUTE OPERATIONAL WORK BEFORE ACTING — NEVER DO IT, NEVER HAND IT TO THE USER. Before any operational action the orchestrator stops and answers in order: operational work is not its own; an existing subagent that covers it gets it with its brief; if none covers it, its work is to propose creating or modifying an agent/subagent and ask the user's authorization; it never does the work itself and never asks the user to execute it — a blocked delegation is reported with its evidence and the unblocking decision is asked for, the user being asked only for decisions and authorizations. Work is classified by type before planning (develop, document, deploy, or a type the project defines) and follows the workflow agreed for that type — a project may hold several agreed workflows, each validated mechanically and by the architect and approved separately, and one type's workflow is never forced onto another. Per type the workflow state is recorded honestly in PLAN.md §0 (`none` / `proposal (pending validation/approval)` / `agreed version N approved on <date>`), never with a false `[x]`. A closed class of pre-authorized start-up delegations (skill-validator runs with an exact command, the architect's workflow content validation, the validator runs of first contact) does not pass brief validation, so the assignment brief validation depends on can always be sent; the fixed-form assignment ships as `briefing/assets/fixed-brief-template.md`. The tester is described for every point of use. `adopting-work-system` is split into `detecting-work-system` (detect, classify, record) and `designing-workflow` (adopt, co-design, validate — with its own `scripts/check-workflow.py`): the bundles now carry 11 skills, identical in both. Hard rules: 29 in the definition document, 27 in both prompts. The OpenCode orchestrator prompt goes from 860 to 888 lines and the Codex prompt from 939 to 970. The delegation allowlist (`permission.task`) is documented as a future candidate and implemented in no agent file. No live model run; the smoke test stays yours.

Applied 11 Dec 2026 (v44). The state the orchestrator previously left unrecorded is now registered: first contact is recorded in PLAN.md §0 with its date/time, the definition version and the four detections checked with their evidence, and the task state is recorded in §10 (pending | in progress | blocked | done, with date/time and next step), updated by appending a new Task state: line — the last one is current, the previous one is never rewritten. On opening a session the orchestrator reads §0 and §10 before anything else and tells you when first contact happened and whether a task is pending, in progress or blocked. One new hard rule: RECORD THE STATE, READ IT ON OPENING — without a record, first contact is not done and nothing is delegated as if the state were known. Mechanical checks C10–C12 verify both records. Hard rules: 28 in the definition document, 26 in both prompts. The OpenCode orchestrator prompt goes from 846 to 860 lines and the Codex prompt from 925 to 939 (the rule's title in the core checklist, its full text with the hard rules, and one session-opening trigger line; the core does not grow in substance). No live model run; the smoke test stays yours.

Applied 9 Dec 2026 (v43). The procedure leaves the always-loaded prompts and moves into seven new skills — `reviewing-code`, `adopting-work-system`, `building-panorama`, `escalating-fronts`, `managing-roster`, `authoring-fixtures`, `following-language-guide` — so the bundles now carry 10 skills, identical in both bundles. The OpenCode orchestrator prompt goes from 1,033 to 846 lines and the Codex prompt from 958 to 925 (the Codex cut is conservative: a depth-1 worker cannot be assumed to load a skill by name, so Codex pointers name the skill by its exact path and instruct the worker to read the file directly). One new hard rule: VALIDATE A WORKFLOW BEFORE IT RULES — a workflow governs only after mechanical validation of its structure, content validation by the architect, and the user's approval; the orchestrator never validates its own draft alone. Hard rules: 27 in the definition document, 25 in both prompts. The reviewer and the architect keep only identity, limits, inputs and gate: their procedure now lives in `reviewing-code` and `building-panorama`. The best-practices review is a checklist inside `reviewing-code`, executed by the reviewer — not a role. `evaluate-team` step 7 now points to `building-panorama` instead of paraphrasing the architect's mandate.

Applied 9 Dec 2026 (v42). Now also: the architect and the technical lead ship as generic base definitions (`.opencode/agents/architect.md`, `.opencode/agents/technical-lead.md`) — first contact specialises them into families and creates instances per project, after your approval. A default draft workflow ships as `templates/WORKFLOW.md` — the starting draft the orchestrator proposes and co-designs with you, never an imposed workflow. The self-conformance validator now also checks that every §5 criterion covers §4 steps (`covers: 4.1, 4.2`) and, when a framework is detected, that every §4 step carries its `change: <slug> task: <slug>`. The orchestrator states the definition version (v42) in its first message, and the version is recorded in the PLAN.md template and in a plain `VERSION` file.

Applied 25 Nov 2026 (v37, parts A and B) — the 12 items from the first-contact analysis run against v36, in generic, portable form: the declared-scope green light + the two-axes rule (one coherent change), Requested scope, Clearing confusion, improve verdicts applied or explicitly deferred, re-crossing the workflow against the roster after creating or deleting a role, verifying effective permissions, measuring when two sources contradict, verify-report on relations between files, backing up before editing an unversioned file, reading back a created definition against its approved proposal, and opening with the first steps. Hard rules: 22 → 23 in both prompts (25 in the definition document). Part B of v37 — the new-project branch — is now applied in this same version: on a new project the panorama is the requirements and the architecture as defined so far, the roster is generated from the chosen stack, and the instruction file is created under 200 lines; the sequence plan → approval → panorama + green light → implementation does not change. No new hard rule: 23 in both prompts (25 in the definition document). The guide sync follows. The previous sync (24 Nov 2026, v36) is obsolete; its changes stay in force via the literal copies.

Re-synced 24 Nov 2026 (v36) with the updated guide
`agentes-orquestadores-open-source`: the per-batch team check
is now applied — before launching each batch, the orchestrator
lists the boundary decisions it contains, names the specialist
of each domain they touch and confirms the team includes them;
a missing specialist is added before delegating, or the reason
that decision needs no specialist is recorded in PLAN.md, and
an omitted specialist is a named failure even if the batch's
outcome was correct. It lands as a new hard rule (21 → 22 in
both prompts) and as a step in the delegation discipline. The
skills and their validators need no change and were re-run
successfully in both bundles. The previous sync (24 Nov 2026,
v35) is obsolete; its changes stay in force via the literal
copies.
Re-synced 24 Nov 2026 (v35) with the updated guide
`agentes-orquestadores-open-source`: the 8 rules from the
first-contact postmortem that were missing or only partial are
now applied in generic, portable form — B (portability boundary
before writing a reusable artifact), C (never cite stale state
in a brief), D (conformance pass before the user gate), E
(skills are built with TDD), F (equivalence is verified, never
assumed), G (correct PLAN.md's own obsolete datum when
detected), H (one material decision per turn at gates) and J
(approved handover items run as pre-flight). The other three
rules — A, I, K — are NOT added: they were already covered.
Hard rules: 18 → 21 in both prompts. The `briefing` skill
gains the stale-state step (now 9 steps) and the delegation
discipline gains the matching lines; the validators need no
change and were re-run successfully in both bundles. The
previous sync (24 Nov 2026, v34) is obsolete; its changes stay
in force via the literal copies.
Re-synced 24 Nov 2026 (v34) with the updated guide
`agentes-orquestadores-open-source`: rename of skill, script,
asset, validator-mode and guide-anchor identifiers to English
(the skills created in v30 under Spanish names are now
`verify-report` and `evaluate-team`; the validator scripts are
now `validate-*.py`; the brief asset is now `brief-template.md`;
the validator modes are now `citations`/`recount`; the guide
anchors are now `#flow`/`#escalation`/`#evaluation`). The design
does not change, only the identifiers. The previous sync (24 Nov
2026, v33) is obsolete; its changes stay in force via the literal
copies.
Re-synced 24 Nov 2026 (v33) with the updated guide
`agentes-orquestadores-open-source`: full alignment to English for
standardisation — the design does not change, only the language.
The definition document (v33, 465 lines), the guide, this README,
the templates and the skills are now in English; the two Spanish
rules in the prompts ("NEVER CONCLUDE ABSENCE FROM ONE FAILED
LISTING", "VERIFY THE TOOLSET BEFORE ACTING") are translated;
templates renamed (`EVALUATION.md`,
`PROJECT.example-dotnet47.md`, `harness-structure.txt`) with all
references updated. The previous sync (23 Nov 2026, v32) is
obsolete; its changes stay in force via the literal copies. The
per-batch check (crossing the team against each batch's decisions
before launching it) and the 11 rules A–K from the postmortem were
NOT applied: David has not approved them yet. No
plugin, hook or MCP was applied either: the shared
mechanism across harnesses is the skills.
Re-synced 23 Nov 2026 (v32) with the updated guide
`agentes-orquestadores-open-source`: the DOCUMENTER's mandate
expands — besides keeping the documentation in sync with the
change, it WATCHES THAT DECISIONS ARE NOT DOCUMENTED IN CODE:
decisions live in the PROJECT DECISION RECORD,
outside the code, never in code or comments (the record can
be a vault, a decision log, ADRs; the concrete mechanism is
the project's choice; in the project where it was tested, the Obsidian vault was the best
option, OPTIONAL and per project, not a design prescription) — and the
list of generatable roles is RESOLVED: security + documenter +
domain specialists + sub-orchestrator; the sub-orchestrator
stays as a SCALABILITY RULE, generated per task under the
escalation rule and with user approval. It closes the open
point from v31. The bundles' skills are updated by another
agent in parallel (outside this round); `briefing` and
`verify-report` were verified identical between bundles and
unchanged. The previous sync (23 Nov 2026, v31) is
obsolete; its changes stay in force via the literal copies. The
per-batch check (crossing the team against each batch's decisions
before launching it) and the 11 rules A–K from the postmortem were
NOT applied: David has not approved them yet. No
plugin, hook or MCP was applied either: the shared
mechanism across harnesses is the skills.
`agentes-orquestadores-open-source`: the architect and the technical lead
become BASE roles — the base goes from 4 to 6 roles (orchestrator +
coder + tester + reviewer + architect + technical lead) — and the
panorama stage with the architect's explicit green light is a
MANDATORY stage of the base flow, not conditional (the
conditional "without a specialist, the panorama is the planning
evidence" is removed). The architect knows 100% of the project and its EXPLICIT
GREEN LIGHT on that understanding, recorded with evidence in
`PLAN.md` §9, is the gate before delegating or generating any
code, at all levels including Level 0 (there scoped to the
changed files and their immediate surroundings: a quick confirmation, not a
full review cycle; minimum §9 entry: files +
confirmation). The technical lead evaluates each task and proposes who it
is assigned to (checks whether there is a suitable subagent or proposes creating a new one;
the orchestrator decides and consults the user; it writes no project code
or contacts the user directly). General
multiplicity rule: no role is limited to a single instance; the number
of instances per role is decided per project in the first-contact
evaluation and re-assessed in the periodic one (architects by
domains, technical leads by area or front, coders by
language/architecture/subsystem). The generatable roles are left with
security and documenter (plus domain specialists and
sub-orchestrator, as in v30). The bundle still ships 4 agent
files: the architect and the technical lead have no file of their own; the
orchestrator generates them on first contact after your approval. The 3
skills do not change in this round (identical between bundles). The
previous sync (23 Nov 2026, v30) is obsolete; its changes
stay in force via the literal copies. The per-batch check (crossing
the team against each batch's decisions before launching it) and the
11 rules A–K from the postmortem were NOT
applied: David has not approved them yet. No
plugin, hook or MCP was applied either: the shared
mechanism across harnesses is the skills.
`agentes-orquestadores-open-source`, which brings the slimming of the
definition (the orchestrator prompt goes from 998 to 856 lines: the
procedure leaves the always-loaded prompt and stays in three new
skills with validator scripts — `briefing`, `verify-report` and
`evaluate-team`, in `.agents/skills/`, same content in OpenCode and
Codex, stdlib-only Python scripts run through the tester) and
the expanded mandate of the architecture specialist (builds the
complete panorama of the project — requirements, architecture, database,
specifications, code, permissions — before validating, validates
against that panorama and can stop/veto development that breaks the defined
architecture, with the veto recorded and with evidence; generic
rule: without a trace to the requirement, there is no sign-off), the architect as
a family (base + specialised by domain, e.g. authorization) with
its CAPACITY assessed in the periodic evaluation (overload or
a domain of its own → generate another; repeated failure in a domain → split
the role, not keep iterating with the same one), the panorama stage in the
agreed workflow (after plan approval and before implementing,
gate = the specialist's sign-off), and the panorama → gates → implementation sequence
check in the evaluation (first contact
and periodic) and in the self-evaluation, which goes from seven to EIGHT
questions (if implementation started without panorama or gates, it is
recorded as a FAILURE with evidence, not a minor observation). The 3
skills were built with TDD (RED without the skill → GREEN with the skill
and its validator, plus one portability variant per skill); the
`evaluate-team` validator tolerates `###` subsections inside
`PLAN.md` §9. The previous sync (19 Nov 2026, v29) is
obsolete; its changes stay in force via the literal copies. The
per-batch check (crossing the team against each batch's decisions
before launching it) and the 11 rules A–K from the postmortem were NOT
applied: David has not approved them yet. No
plugin, hook or MCP was applied either: the shared
mechanism across harnesses is the skills.

## What it contains

- `.opencode/agents/orchestrator.md` — primary; it plans itself, owns `PLAN.md`,
  manages its roster (creating/modifying/removing subagents in `.opencode/agents/`), detects
  the work-definition system and co-designs the workflow with the user, and evaluates itself at
  three moments: first review of a project, periodic, and self-evaluation (changes
  to its own definition require your approval). Under the escalation rule it can generate
  sub-orchestrators per front and per task (a single principal; none by default). The
  base is 6 roles (orchestrator + coder + tester + reviewer + architect + technical
  lead): the architect builds the complete panorama of the project and its explicit
  green light, recorded with evidence in `PLAN.md` §9, is the gate before delegating
  code; the technical lead evaluates each task and proposes who it is assigned to.
- The architect and the technical lead ship as generic base definitions in the bundle (`.opencode/agents/architect.md`, `.opencode/agents/technical-lead.md`). The orchestrator
  specialises them on first contact into families and creates instances per project, after your approval. The architect can be a
  family (generic + specialised by domain, e.g. authorization); the technical lead
  too (e.g. one per area or front). No role is limited to a single instance:
  the number of instances per role is decided in the first-contact evaluation and
  re-assessed in the periodic one.
- `.opencode/agents/coder.md` — template of the coder family: the generic as base
  and, when the project asks for it, coders specialised by language, architecture or
  subsystem; each coder is the sole writer of the files in its brief and executes
  against an approved `PLAN.md`.
- `.opencode/agents/tester.md` — only executes and reports evidence; it does not edit code.
- `.opencode/agents/reviewer.md` — read-only, clean context; it does not repeat build/suite,
  it is the executor of the diff's code quality review (detected conventions, clarity,
  no duplication or dead code, explicit errors, fit with the neighbouring code;
  findings by severity) and it is not an architect: it does not decide architecture, boundaries,
  contracts or APIs.
- `.agents/skills/` — 13 skills, twelve with validator scripts (Python, stdlib
  only): `briefing` (7-element briefs, max 6 verifiable
  items, never cites stale state, with `scripts/validate-brief.py` and the
  `assets/brief-template.md` template), `verify-report` (re-verification
  by direct reading, with `scripts/validate-report.py`: `citations`,
  `recount` and `self-conformance` modes) and `evaluate-team` (first-contact and
  periodic evaluation, six-criteria rubric and self-evaluation in eight
  questions, with `scripts/validate-evaluation.py`); `reviewing-code` (review
  checklist, five quality criteria, best-practices checklist, with
  `scripts/check-review.py`), `detecting-work-system` (work-definition system detection, work-type
  classification, workflow state per type, with `scripts/check-work-system.py`),
  `designing-workflow` (workflow adoption, co-design and validation before
  it rules, with `scripts/check-workflow.py`),
  `building-panorama` (panorama checklist, declared-scope green light, with
  `scripts/check-panorama.py`), `escalating-fronts` (escalation triggers and
  packs, with `scripts/check-escalation.py`), `managing-roster` (roster changes
  with read-back against the approved proposal; no validator — the read-back is
  verified by hand), `authoring-fixtures` (one fixture per rule or case, with
  `scripts/check-manifest.py`), `following-language-guide` (current language
  guide before writing code, with `scripts/check-language-guide.py`),
  `optimizing-plan` and `saving-context-handoff` (the two user-invoked-only
  commands, with `scripts/check-plan-archive.py` and `scripts/check-handoff.py`; their
  thin OpenCode adapters ship in `.opencode/commands/`). The
  orchestrator loads them on demand and runs their validators through the tester; a
  validator that fails is stop-and-fix, never proceed.
- `templates/PLAN.md`, `templates/PROJECT.md`, `templates/EVALUATION.md` (§9 template),
  `templates/WORKFLOW.md` (default draft workflow), `templates/harness-structure.txt` (portable core across harnesses) and
  `templates/PROJECT.example-dotnet47.md` (filled example with the rules of your legacy
  stack, not applied to your repo).

There is no `planner.md`: delete it if you had one in a repo. No file is needed for
`explore` or `plan`: OpenCode already ships them.

## Installation (same on macOS, Linux and Windows)

1. Copy the 6 files in `.opencode/agents/` to your
   project's `.opencode/agents/` folder, or to the global one for all your projects (the bundle ships 6 agent
   files; the architect and the technical lead ship as generic base definitions, specialised
   on first contact after your approval):
   - macOS/Linux: `~/.config/opencode/agents/`
   - Windows: `%USERPROFILE%\.config\opencode\agents\`
2. Replace `<cloud-model-id>` in each of the 6 agent files (the marker
   appears only there, not in the templates) with the cloud model
   identifier you have connected in OpenCode (the prompts name no provider or language; the
   stack of each project goes in its per-project file, template `templates/PROJECT.md`).
3. Save `templates/PLAN.md` at the repo root as `PLAN.md` when you start a
   Level 2/3 task and approve it before any code is written.
4. Copy `.agents/skills/` to your project's `.agents/skills/` folder (the 3
   skills with their validator scripts; the orchestrator loads them on demand and runs
   their validators through the tester).

## Verification done in this re-sync (23 Nov 2026, v32)

- Expanded documenter mandate in document §3, in both prompts and in the own skill: besides keeping the documentation in sync with the change, it watches that decisions are not documented in code; decisions live in the project decision record, outside the code, never in code or comments (the record can be a vault, a decision log, ADRs; the concrete mechanism is the project's choice). 0 mentions of "Obsidian" in the executable prompts: it only appears in document §16 as the example from the project where it was tested (Obsidian vault, optional and per project, not a design prescription).
- RESOLVED generatable-roles list: security + documenter + domain specialists + sub-orchestrator, the same in both prompts and in the own skill. The sub-orchestrator stays as a scalability rule (generated per task under the escalation rule, with user approval). The v31 open point is closed, with its reason in document §16.
- Lines: v32 document, 461 (v31: 454); OpenCode prompt, 890 (was 885); Codex prompt, 804 (was 797). The v31 document stays intact as a snapshot (md5 `3e6014d430af7de0ac3142269ddf0b7a`, verified before and after).
- The Codex file carries the same changes in its equivalent sections (valid TOML; 0 mentions of "planner", other harnesses or "openspec" in the prompt; in Codex the sentence says "specialist roles" instead of "GENERABLE roles", because that prompt does not use that term). The `briefing` and `verify-report` skills are byte-for-byte identical between both bundles (md5 `bdd49dfae99ab806c68b0525d8301520` and `3529f3e7376eda41353fa19466301ab5`) and do not change in this round. `evaluate-team` was re-synced in this round (fixes the v31 drift: the architect no longer appears as generatable, it is base with green light; the generatable list is the v32 one; the documenter carries the expanded mandate; step 9 proposes the 6-role base) and stays identical between both bundles; its validators were re-run successfully in both.
- The `opencode-agents-bundle-v32.zip` zip was regenerated after updating this README; the v31 zip was deleted. README and `orchestrator.md` inside the zip match the files (empty diff).
- Guide: the coordinator applied the guide edit (artifact `agentes-orquestadores-open-source`) after this re-sync: documenter bullet, SCALABILITY RULE lines of the sub-orchestrator, DOMAIN SPECIALISTS label and header note to v32. The builder verified with a comparison script that the guide's orchestrator block is byte-identical to the body of `orchestrator.md` (same SHA-256, 872 body lines, 890 total).
- The per-batch check (crossing the team against each batch's decisions before launching it) and the 11 rules A–K from the postmortem were NOT applied: David has not approved them yet. No plugin, hook or MCP either: the shared mechanism is the skills.

## Verification done in this re-sync (23 Nov 2026, v31)

- The architect and the technical lead are base roles (6 roles: orchestrator, coder, tester,
  reviewer, architect, technical lead), each with its own visible section in the
  prompt and in document §3; the architect leaves the generatable-roles list, which
  is left with security and documenter (plus domain specialists and sub-orchestrator,
  as in v30). The conditional "without a specialist, the panorama is the planning
  evidence" is removed from document §6 and from both prompts: the panorama stage
  is mandatory and its gate is the architect's explicit green light, recorded with
  evidence in `PLAN.md` §9 (0 remaining mentions of the conditional outside the
  version history).
- New hard rule in both prompts and in document §13: "NO CODE WITHOUT THE
  ARCHITECT'S EXPLICIT GREEN LIGHT" (hard rules: 17 → 18 in each prompt, 19 → 20
  in the document). The green light applies at all levels including Level 0,
  there scoped to the changed files and their immediate surroundings, with a minimum
  §9 entry (files + confirmation). Self-evaluation question 8 in the document
  is rewritten to include the explicit green light.
- General multiplicity rule: no role is limited to a single instance; the
  number of instances per role is decided in the first-contact evaluation and
  re-assessed in the periodic one (architects by domain, technical leads by area or
  front, coders by language/architecture/subsystem).
- Lines: v31 document, 454 (v30: 426); OpenCode prompt, 885 (was 856); Codex
  prompt, 797 (was 763). The v30 document stays intact as a snapshot
  (md5 `dda5a89ac85dea1d4375db269def8a6c`, verified before and after).
- The Codex file carries the same changes in its equivalent sections (valid TOML;
  0 mentions of "planner", other harnesses or "openspec" in the prompt; in
  Codex the sentence says "specialist roles" instead of "GENERABLE
  roles", because that prompt does not use that term). The 3 skills are byte-for-byte identical
  between both bundles (`diff -r` with no differences) and do not change in this round.
- The `opencode-agents-bundle-v31.zip` zip was regenerated after updating this README;
  the v30 zip was deleted. README and `orchestrator.md` inside the zip match the
  files (empty diff).
- The per-batch check (crossing the team against each batch's decisions before
  launching it) and the 11 rules A–K from the postmortem were NOT applied: David has not
  approved them yet. No plugin, hook or MCP either: the shared mechanism
  is the skills.

## Verification done in this re-sync (23 Nov 2026, v30)

- Literal diff of the guide's orchestrator block against
  `.opencode/agents/orchestrator.md`: identical character by character
  (60,504 characters in both, except the trailing newline), verified
  by the guide builder when applying the edit. The prompt went from 998
  to 856 lines: the procedure left the always-loaded prompt and stayed
  in the 3 new skills.
- Descriptive part verified: new section "The three skills"
  (`briefing`, `verify-report`, `evaluate-team`, with validators in
  stdlib-only Python run through the tester; `.agents/skills/`
  paths in OpenCode and Codex, `.claude/skills/` in Claude Code); the
  architecture specialist card covers the complete panorama before
  validating, validation against that panorama and the preventive
  veto (without a trace to the requirement, there is no sign-off); the periodic evaluation
  assesses CAPACITY and the architect as a family; the agreed workflow includes the
  panorama stage with its gate; the self-evaluation goes to eight questions
  with the panorama → gates → implementation sequence check.
- The Codex file carries the same slimming and the same two new inputs
  (valid TOML; no mentions of "planner", other harnesses or
  "openspec" in the prompt; 763 lines, was 704; in Codex the sentence says
  "specialist roles" instead of "GENERABLE roles", because that prompt does not use
  that term). The 3 skills are byte-for-byte identical between both bundles
  (diff -r with no differences); the 3 validators compile in both.
- TDD of the 3 skills (RED without the skill → GREEN with the skill and its
  validator, plus one portability variant per skill): the RED of
  `briefing` failed (10 verifiable items, above the cap of 6) and the
  GREEN passed (6 items, exit 0, in both briefs); the REDs of
  `verify-report` and `evaluate-team` passed in essence and their GREENs
  passed with the validator (the `evaluate-team` one records the
  sequence FAILURE with evidence). GREEN finding: the
  `evaluate-team` validator gave a false negative with `###` subsections inside
  `PLAN.md` §9; fixed in both bundles (the §9 block cuts only
  at level-1–2 headings) and re-tested.
- Precision nuance, same as in v25–v29: in the guide's HTML source
  angle-bracket markers are escaped as entities
  (`&lt;cloud-model-id&gt;`), so the identity is exact at the level of the
  text that is copied, not of the raw HTML bytes.
- The guide records version v30 (23 Nov 2026) in its header
  update note; version v30 lives in the versioned
  document.
- The per-batch check (crossing the team against each batch's decisions
  before launching it) and the 11 rules A–K from the postmortem were NOT
  applied: David has not approved them yet. No plugin,
  hook or MCP either: the shared mechanism is the skills.

## Verification done in the previous re-sync (19 Nov 2026, v29)

- Literal diff of the guide's orchestrator block against
  `.opencode/agents/orchestrator.md`: identical character by character
  (60,409 characters in both, except the trailing newline), verified
  by the guide builder when applying the edit; the two insertions
  (architecture specialist mandate in the generatable-roles list
  and re-assessment of generatable roles in the periodic
  evaluation) stayed with the bundle's exact text.
- Descriptive part verified: the generatable-roles card carries
  the architect's mandate in Spanish (validate that development has no
  deviations or wrong implementations by the
  subagents, report each deviation with its evidence, propose
  changes, best practices and concrete definitions together with the
  user, read-only, without fixing code itself) and the
  periodic evaluation card (Moment 2) adds the re-assessment of the
  generatable roles against the project's current state.
- The Codex file carries the same mandate and the same re-assessment
  in its equivalent sections (valid TOML; no mentions of
  "planner", other harnesses or "openspec" in the prompt; in Codex the
  sentence on re-assessment says "specialist roles" instead of "GENERABLE
  roles", because that prompt does not use that term).
- Precision nuance, same as in v25, v26, v27 and v28: in the guide's HTML
  source the angle-bracket markers are escaped as entities
  (`&lt;cloud-model-id&gt;`), so the identity is exact at the level of the
  text that is copied, not of the raw HTML bytes.
- The guide records version v29 (19 Nov 2026) in its header
  update note; version v29 lives in the versioned
  document.
- The per-batch check (crossing the team against each batch's decisions
  before launching it) was NOT applied: David has not approved it
  yet.

## Verification done in the previous re-sync (19 Nov 2026, v28)

- Literal diff of the guide's orchestrator block against
  `.opencode/agents/orchestrator.md`: identical character by character
  (59,485 characters in both, except the trailing newline), verified
  by the guide builder when applying the edit; the two insertions
  (new hard rule on official documentation and component-and-docs bullet in each brief) stayed with the bundle's exact text.
- Descriptive part verified: the distilled-rules list goes from
  ten to eleven ("Eleven rules", new point 11), the delegation card
  adds that each brief names the third-party components the
  task touches, with their versions, and requires reading their official documentation before
  writing code, with the mechanism for when the documentation is not
  found (the subagent reports the gap to the orchestrator instead of
  inventing, the orchestrator asks the user which documentation to follow
  and the gap is recorded in PLAN.md).
- The Codex file carries the same rule and the same bullet in its
  equivalent sections (valid TOML; no mentions of
  "planner", other harnesses or "openspec" in the prompt).
- Precision nuance, same as in v25, v26 and v27: in the guide's HTML
  source the angle-bracket markers are escaped as entities
  (`&lt;cloud-model-id&gt;`), so the identity is exact at the level of the
  text that is copied, not of the raw HTML bytes.
- The guide records version v28 (19 Nov 2026) in its header
  update note; version v28 lives in the versioned
  document.

## Verification done in the previous re-sync (19 Nov 2026, v27)

- Literal diff of the guide's orchestrator block against
  `.opencode/agents/orchestrator.md`: identical character by character
  (58,466 characters in both, empty diff), verified by the guide builder
  when applying the edit; the two insertions (measuring the
  instruction file on first contact and the new hard rule) stayed with the
  text requested.
- Descriptive part verified: the distilled-rules list goes from
  nine to ten ("Ten rules", new point 10), the first-contact
  card adds measuring the AGENTS.md/CLAUDE.md (with its repetition
  in the periodic evaluation), and the per-project file card
  adds the "200-line discipline" with its source (Anthropic's documented
  target for the always-loaded CLAUDE.md) and its scope guard
  (it does not apply to agent definitions, plan files or skill bodies).
- The Codex file carries the same rule with "AGENTS.md" only
  (valid TOML; no mentions of "planner", other harnesses or "openspec"
  in the prompt; no mention of CLAUDE.md, by that file's own rule).
- Precision nuance, same as in v25 and v26: in the guide's HTML
  source the angle-bracket markers are escaped as entities
  (`&lt;cloud-model-id&gt;`), so the identity is exact at the level of the
  text that is copied, not of the raw HTML bytes.
- The guide records version v27 (19 Nov 2026) in its header
  update note; version v27 lives in the versioned
  document.

## Verification done in the previous re-sync (18 Nov 2026, v26)

- Literal diff of the guide's orchestrator block against
  `.opencode/agents/orchestrator.md`: identical character by character
  (57,252 bytes in both, except the trailing newline), verified by the
  guide builder when applying the edit; before editing, the same diff
  showed exactly the four gaps (frontmatter reorder, ORDER
  MATTERS note, effective-availability check and new hard rule) and
  no other.
- Descriptive part verified by grep: the distilled-rules list goes
  from eight to nine ("Nine rules", new point 9), the first-contact
  card adds the effective tool-availability check,
  and the OpenCode adapter documents the order restriction (general deny
  first, allows last, always).
- The Codex file carries the new hard rule and the effective-availability
  line in its equivalent sections (valid TOML; no mentions of
  "planner", other harnesses or "openspec" in the prompt).
- Precision nuance, same as in v25: in the guide's HTML source
  the angle-bracket markers are escaped as entities
  (`&lt;cloud-model-id&gt;`), so the identity is exact at the level of the
  text that is copied, not of the raw HTML bytes.
- The guide showed no version label, so there was no label to
  update; version v26 lives in the versioned document.

## Verification done in the previous re-sync (18 Nov 2026, v25)

- Literal diff of the guide's orchestrator block against
  `.opencode/agents/orchestrator.md`: identical character by character
  (55,548 bytes in both, diff with no differences), verified by the guide builder
  when applying the edit; the only previous difference — a newline
  in a replanning step — was aligned in the same edit.
- Independent inspection of the guide (18 Nov 2026): the four insertions
  are verbatim in the orchestrator block, in the requested positions
  (confirmation of the listing on first contact; "NEVER CONCLUDE ABSENCE
  FROM ONE FAILED LISTING" right after "AN INVENTORY IS NOT AN EVALUATION";
  "VERIFY THE TOOLSET BEFORE ACTING" at the end of the hard rules;
  tool check at the start of step 3), and the descriptive
  list "Eight rules distilled by a self-evaluation" includes them
  as points 7 and 8. Precision nuance: in the guide's HTML source the
  angle-bracket markers are escaped as entities
  (`&lt;cloud-model-id&gt;`), so the identity is exact at the level of the
  text that is copied, not of the raw HTML bytes.
- The Codex file carries the same four insertions in its equivalent
  sections (valid TOML; no mentions of "planner", other harnesses or "openspec" in the prompt).
- The guide showed no v24 version label, so there was no label to
  update; version v25 lives in the versioned document.

## Verification done in the previous re-sync (16 Nov 2026, 15:47 CST)

- Literal diff of the 8 synced files against the guide's current blocks
  (verbatim from the artifact inspection, build 2026-11-16T21:38:34Z):
  8/8 identical, except each file's trailing newline. Previous
  diagnosis: `orchestrator.md` (partial, 252 lines), `coder.md`
  (no-delegate passage), `templates/PLAN.md` (§9 and §10 without escalation) and
  `templates/EVALUATION.md` (without escalation section) differed; `tester.md`,
  `reviewer.md`, `templates/PROJECT.md` and `templates/harness-structure.txt`
  were already identical to the guide.
- The work-definition system, present in the bundle via the literal
  copies: `orchestrator.md` contains "NEVER BYPASS THE PROJECT'S
  WORK-DEFINITION SYSTEM" and the "Work-definition system" section (detect on
  first contact, inventory the work in progress, do not create a parallel
  definition, explicit change + task traceability, resume from the
  framework's state); `templates/PLAN.md` brings §0 with the linked active change
  and the state mirror, and its §10 re-reads the change folder first when
  resuming; delegation rule (3) loads the detected framework's skills/commands
  and cites change + task in each brief.
- The co-designed workflow, present in the bundle via the literal
  copies: `orchestrator.md` contains "NEVER IMPOSE A WORKFLOW" and the
  "Workflow co-design" section (detect the existing workflow and adopt it
  mapped, or propose a draft and design it with the user; the workflow only
  governs with approval and recording; follow it and review it in the periodic
  evaluation); step 1 settles it on first contact, step 3 makes the
  plan follow the agreed workflow and the stop conditions include the
  unpassed workflow gate; `templates/PLAN.md` §0 references the approved version
  and its §4 names the workflow stage in each step;
  `templates/PROJECT.md` records the agreed workflow and
  `templates/EVALUATION.md` reviews its state in each periodic.
- The escalation rule, present in the bundle via the literal copies:
  `orchestrator.md` contains "NEVER CREATE A SECOND PRINCIPAL" and the
  "Escalation rule" section (a single principal; four triggers that must
  all hold — Level 2/3 task with 3+ independent and
  disjoint fronts, its own implement→test→review cycle per front, the principal's
  synthesis/re-verification capacity overflowed, cost justified
  in writing —; guardrails: at most one level, no contact with the
  user, no boundaries between fronts, no governance of roster/workflow/
  permissions, no concrete tasks, temporary per front; the failure mode is
  the summary that loses a nuance and its antidote is the uncompressed evidence
  package that the principal re-verifies just the same); step 1 checks
  the triggers in each Level 2/3 task and records them in PLAN.md §9, step
  4 launches the sub-orchestrators per front and step 7 collects their
  evidence packages; `coder.md` accepts its front's sub-orchestrator
  as delegator; `templates/PLAN.md` §9 asks for the per-task escalation
  check and §10 for the per-front state; `templates/EVALUATION.md` brings the
  "Escalation to sub-orchestrators — check per task" section. No
  sub-orchestrator is a file of the bundle: the adopted rule is the rule, not
  the role; the bundle stays at exactly 4 agents.
- No fixed parallelism cap, present in the bundle via the literal copies:
  `orchestrator.md` contains "NO FIXED PARALLELISM CAP" — the design sets no
  maximum number, neither 3 nor any other; it is bounded by (1) disjoint areas, with no two writers
  on the same file or subsystem, (2) the plan states how many agents run
  in parallel and why the work justifies them (the token cost) and (3) the
  orchestrator can synthesise and verify everything it launches; a numeric limit
  exists only if the project sets it in its per-project file. Control grep:
  no phrase from the old cap ("more than 3", "cap of 4") appears any more in
  `orchestrator.md` or in `templates/PLAN.md`. §9 of `templates/PLAN.md` asks for
  "Parallelism for this task: how many subagents run at once and why the
  work justifies it (the design sets no numeric cap)".
- The coder family, present in the bundle via the literal copies:
  `orchestrator.md` speaks of "SPECIALISED CODERS" as variants of the coder role —
  the generic as base and specialised by language, architecture or subsystem,
  each the sole writer of its area, launchable in parallel over disjoint sets of
  files —; `coder.md` opens with "A project may have several coders
  working in parallel, each specialised by language, architecture or subsystem";
  and `templates/EVALUATION.md` asks in the team for the task "How many coders and of
  which speciality (language / architecture / subsystem), each with its area and
  its file list — no overlaps".
- The five audit resolutions, present in the bundle via the literal
  copies (grep over `orchestrator.md` and `templates/PLAN.md`): (1) the
  orchestrator's re-verification is READ-ONLY and from the evidence —
  "Re-verification is READ-ONLY and works FROM THE EVIDENCE" (it reads the
  diagnostics and results the tester ran and reported, the diff and the
  contrast against the requirements; it never runs the suite itself or judges
  quality) and the §8 note of `PLAN.md` says the same in Spanish; (2) the
  parallelism bound by subagent type is SUPERSEDED in this
  re-sync: there is no longer a cap of 3 for work or 4 for
  explorers, but "NO FIXED PARALLELISM CAP" (see the
  verification point above); (3) the
  Level 0 does not skip the first-contact evaluation — ""Straight to coder"
  skips THIS TASK's plan only — it never skips the first-contact roster
  evaluation" — and the levels header repeats it; (4) fix cycles and
  retries per step are THE SAME BUDGET ("THE SAME BUDGET", "max 2
  retries per step, which ARE the max 2 fix cycles"); no counter restarts
  the other, and review cycles are a separate budget that does not restart it either; (5) trivial triage is Level 0 delegated to the coder — ""direct"
  never means you do the task yourself" — and the specialist threshold counts
  domain operations but "never licenses a concrete task": implementing,
  editing, testing or fixing in that domain is delegated from the first
  operation.
- The hard rule and the code review, present in the bundle: `orchestrator.md`
  contains "NEVER DO A CONCRETE TASK YOURSELF" (hard rule and checkable form
  in "CONDUCTOR, NOT MUSICIAN") and step 6 delegates the code review to the reviewer
  without adding quality judgement to its own re-verification; `reviewer.md`
  brings in its `description` "performs the code quality review of the diff" and
  in its prompt "you perform the CODE QUALITY REVIEW of the diff", "You are
  the executor of the code review" and the "CODE QUALITY REVIEW" section with the
  five criteria (detected conventions from the per-project file, reading
  clarity, no duplication or dead code, explicit errors, fit
  with the neighbouring code's patterns) and the report by severity.
- Control of the fix in the bundle: `orchestrator.md` contains the
  "GENERABLE" block in the first-contact evaluation (security
  reviewer, documenter and architecture specialist are assessed from the detected
  stack, only the one the project justifies is generated and it is recorded in
  `PLAN.md` §9 whether it was generated or not, and why; "THE ROSTER IS NEVER A FIXED
  LIST"), the line "The reviewer is NOT an architect (see step 6)" in the
  delegation discipline and step 6 rewritten with the same clarification;
  `reviewer.md` brings in its `description` "Is NOT an architect: does NOT decide
  architecture, boundaries, contracts or APIs" and the "YOU ARE NOT AN
  ARCHITECT" paragraph in its prompt. The bundle has exactly 4 files in
  `.opencode/agents/` (coder, orchestrator, reviewer, tester): there is no
  `security.md` or `documenter.md` and no reference to them.
- The first-contact evaluation rule from the previous sync
  stays present: `orchestrator.md` contains "AN INVENTORY IS NOT AN
  EVALUATION", "NO DELEGATION BEFORE THE RECORDED EVALUATION" and the
  step-1 "PRE-DELEGATION CHECK"; §9 of `templates/PLAN.md` requires the
  full definition read and the team for this task; and
  `templates/EVALUATION.md` opens with the full definitions read, not
  with an "Inventory". Note: the frontmatter is not uniform across agents —
  each block keeps exactly its own (e.g. `coder.md` brings
  `steps: 20` and `permissions` with `shell: deny`, like tester and reviewer).
- `orchestrator.md` includes the "Adopted delegation discipline" section (7-element brief,
  orchestrator re-verification before marking done in
  `PLAN.md`, resumable state), references `templates/EVALUATION.md` as
  the evaluation record format and clarifies that the coder's first relaunch IS fix cycle 1 (max 2 cycles in total).
- `coder.md` includes the line about not launching or delegating subagents (depth 1).
- `templates/PLAN.md` brings §10 (resumable state), §11 (plan learning) and
  §12 (quality gate and gap-check); its §6 was aligned with the tester
  ("NOT VERIFIED ON THIS OS" + exact command, not "static review only") and §9
  is no longer circular: it points to `templates/EVALUATION.md`.
- `templates/harness-structure.txt` no longer lists `explorer` as a `.md` file:
  `explore` is built into OpenCode and needs no file.
- Control grep over the 4 agents: without the old phrases with Windows as
  default ("En Windows compila…" / "Windows machine or CI"), without `planner` as
  a subagent and without leaks of the originating project's specificity
  (no tool names, domains or objects of that project); the
  specialist's domain is defined in the per-project file.
- Includes the "Hard rules from self-evaluation" section in `orchestrator.md`
  (six rules in general form: divergences in both directions, mandatory `PLAN.md`
  in Tier 2, no duplicating the specialist with a generic threshold,
  no dangerous intermediate states between calls, briefs calibrated to the
  step budget, and explicit approval to change its own
  definition) and the abort-command note in §8 of `templates/PLAN.md`.

## Suggested test (without touching corporate code)

On a personal project or test branch, ask the orchestrator for a 2–3 step
Level 2 task: it must write `PLAN.md` and wait for your approval, delegate to coder, make
tester report real commands + exit codes (or "not verified on this OS")
and close with reviewer in clean context. If it proposes a separate planner or assumes a
stack without reading the project, the prompt was not applied as expected.

## Pending (David's decision)

- Replace `<cloud-model-id>` with its real model and copy the bundle to its repo/global:
  not applied to any repo or tested against real code.
