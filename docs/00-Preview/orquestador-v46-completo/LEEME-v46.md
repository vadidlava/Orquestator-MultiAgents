# Orchestrator v46 bundle

Manual release snapshot from December 18, 2026.

## Contents

- `Definicion-del-orquestador-v46.md` contains the full 857-line definition.
- `opencode-agents-bundle/` contains six agent definitions, 13 skills, templates including `templates/WORKFLOW.md`, two thin adapters in `.opencode/commands/`, a README, and `VERSION`. The orchestrator prompt is 907 lines, up from 888 in v45.
- `codex-agents-bundle/` contains the `AGENTS.md` template, the 994-line `.codex/orchestrator.md` prompt (970 in v45), five `.codex/agents/*.toml` worker definitions, `.codex/config.toml`, templates including `templates/WORKFLOW.md`, a README, and `VERSION`. Its 13 shared skills add `agents/openai.yaml` metadata to the two user commands.

## Release history

### v46 (December 18, 2026)

1. First-contact and periodic evaluations require a consistency matrix with one row per agent. It records use points, effective tools, restriction source, write area, and workflow stages. Restriction sources are `harness-enforced`, `prompt-instructed`, and `inherited-from-parent`. An empty or contradictory cell requires an `improve` verdict.
2. `evaluate-team/assets/use-points.md` defines the closed set of use points for base and generatable roles. Role descriptions summarize them for routing in all three harnesses. Record an uncovered point as a deferred `improve` with a reason. It blocks delegation when the current task needs it.
3. `validate-evaluation.py` checks that team and workflow agents have a verdict and matrix row, `improve` verdicts have an applied or deferred disposition, and every use point is covered or marked `improve`. Deferred improvements require a reason and trigger. Mechanical failure stops delegation. Humans make semantic judgments.
4. Record the periodic evaluation trigger's type, evidence, and date, with fixtures for the count boundaries. Repeated failures still require human detection.
5. Ordinary briefs include `Original request (verbatim)` before `TASK`. A marked excerpt can declare redactions. Pre-authorized fixed briefs declare their exemption. The validator checks presence. Humans verify fidelity.
6. For Tier 0, the coder implements and the tester runs the single build or test command and reports evidence. The scoped green light still applies. This tier skips a plan and reviewer. Failure escalates to Tier 1.
7. The user explicitly invokes `optimizing-plan` and `saving-context-handoff`. OpenCode uses `.opencode/commands/<name>.md`, Claude Code uses `.claude/skills/` with `disable-model-invocation: true`, and Codex uses `$<name>` with `allow_implicit_invocation: false` in `agents/openai.yaml`. The procedure stays in the shared skill. At first contact, a coder creates the adapters from an exact file list. `optimizing-plan` moves closed rows verbatim into the single append-only `docs/PLAN-ARCHIVE.md` under an approved manifest, with block hashes, an index, and stable IDs. This is the sole enumerated exception to append-only `PLAN.md` updates. The orchestrator can suggest it after the project's line threshold. `saving-context-handoff` keeps the current `HANDOFF.md` beside `PLAN.md` and moves the previous one to history. On opening, read the handoff after §0 and §10. In a conflict, follow §10 and report it. The documenter writes both artifacts. The orchestrator synthesizes and applies the approved `PLAN.md` replacement.

Each bundle has 13 skills, 12 with validators. The definition has 29 hard rules and each prompt has 27. This release amended `APPEND TO PLAN.md` and `RECORD THE STATE`. Effort remains outside the definitions, and the delegation allowlist remains a documented candidate. See §16 of the definition.

### v45 (December 13, 2026)

The previous release stalled at first contact because validating the tester's first brief required the tester. The orchestrator then asked the user to run the validators and applied one workflow to different work types.

1. Added **ROUTE OPERATIONAL WORK BEFORE ACTING — NEVER DO IT, NEVER HAND IT TO THE USER**. Delegate to a suitable subagent with a brief. If a role is missing, propose creating or changing it with user approval. Report blocked delegation with evidence and request the decision that resolves it. The totals reached 29 hard rules in the definition and 27 per prompt.
2. Classify work by type before planning, then validate and approve each workflow separately. `PLAN.md` §0 records `none`, `proposal (pending validation/approval)`, or `agreed version N approved on <date>` for each type. A named proposal can complete that part of the first-contact record while approval is pending.
3. A closed class of pre-authorized pre-flight delegations covers read-only skill validators with exact commands, the architect's workflow content validation, and first-contact validator runs. These use a fixed brief that can be dispatched before ordinary brief validation. See `briefing/assets/fixed-brief-template.md` and the validator's `--fixed` mode.
4. The tester's description covers validator runs, first-contact and mechanical checks, and verification after a phase. The tester returns evidence and leaves fixes to the coder.
5. Split `adopting-work-system` into `detecting-work-system` and `designing-workflow`. The first reports the actual status per work type. The second includes `scripts/check-workflow.py` to validate a workflow before it governs. Both bundles now have the same 11 skills.
6. `evaluate-team` reads the latest delegation count, `validate-brief.py` resolves citations in hidden directories and supports `--fixed`, and C10 accepts a genuine intermediate proposal while rejecting a false completion tick.
7. OpenCode's `permission.task` remains a candidate in §15 because the design spans multiple harnesses. See §16 for release details.

### v44 (December 11, 2026)

First contact is recorded in `PLAN.md` §0 before delegation, including the date and time, definition version, and evidence for the stack, work-definition system, team evaluation, and workflow. §10 records `Task state: pending | in progress | blocked | done`, the update date, and the next step. Append changes and treat the last line as current. On opening, read §0 and §10 and report the first-contact date and current task state. Added **RECORD THE STATE, READ IT ON OPENING**, bringing the totals to 28 hard rules in the definition and 26 per prompt. `self-conformance` gained C10–C12 and single-mutation fixtures for missing first-contact evidence and invalid or undated task state. See §16.

### v43 (December 9, 2026)

Moved procedures to seven skills with validators and fixtures (`reviewing-code`, `adopting-work-system`, `building-panorama`, `escalating-fronts`, `managing-roster`, `authoring-fixtures`, and `following-language-guide`). Both bundles now have 10 identical skills. OpenCode's prompt went from 1,033 to 846 lines and Codex's from 958 to 925. Codex uses `.agents/skills/<name>/SKILL.md` paths because loading skills by ID at depth 1 was unverified. Added **VALIDATE A WORKFLOW BEFORE IT RULES**, requiring a mechanical check, the architect's content validation, and user approval. The definition reached 27 hard rules and each prompt 25. `reviewing-code` and `building-panorama` now carry the reviewer and architect procedures. The reviewer applies the best-practices checklist. The team defines severity levels and the OS portability check. Step 7 of `evaluate-team` points to `building-panorama`. See §§15–16.

### v42 (December 9, 2026)

`self-conformance` checks that each §5 criterion covers numbered §4 steps using `covers: 4.1, 4.2`, and that framework-backed steps contain `change: <slug> task: <slug>`. Humans still check the intended change, task, and wording. The version appears in both S1 prompt cores, the first-contact opening, the `PLAN.md` template header and §0, and each bundle's `VERSION`. Added generic files for the architect and technical lead, both base roles since v31. First contact still specializes roles where needed. Both bundles gained `templates/WORKFLOW.md` as a starting point for co-design. Rule counts stayed at 26 in the definition and 24 per prompt. See §16.

### v41 (December 8, 2026)

Added the optional fixture-author role. It writes one fixture per rule or case for a skill or workflow validator, with one mutation from a passing case and an expected outcome in the self-test manifest. The coder owns rules, skills, workflows, and validator code. The tester runs checks and reports evidence. Generate the role when fixture authoring recurs or a coder repeatedly struggles with it. The base roster remains at six and the role has no bundled definition. Rule counts stayed at 26 and 24. See §16.

### v40 (December 8, 2026)

Named §4 of `PLAN.md` as Steps in the OpenCode prompt. Added mechanical self-conformance check H5 to `validate-report.py`. It verifies sections 0–12 in order, each step's `stage:`, `owner:`, and `Done when:`, and that all files named in §4 also appear in §3. Humans still check semantic agreement. Rule counts stayed at 26 and 24. See §16.

### v39 (December 2, 2026)

Applied the closeout findings. Check skills against effective permissions, keep `PLAN.md` append-only, quote the relevant evidence in briefs, compare the plan with itself, require supporting artifacts before granting authority, record the periodic threshold in §9 and running count in §10, exercise a mechanism on the task that introduces it, follow the validator when it differs from prose, version workflows when stages or gates change, and use one mutation per fixture.

Added the immutable S1 core and aids H1–H6 for the batch checklist, overdue evaluation alerts, append-only checking, brief calibration, self-conformance, and skill-permission checks. The core lists the 24 prompt rules and the orchestrator's core duties. The definition has 26 hard rules, each prompt has 24, and the prompts grew by 66 OpenCode lines and 56 Codex lines. Operational work goes to a subagent. Report approval blockers with evidence. See §16.

### v38

Corrected the Codex adapter. The orchestrator runs in the main session, whose 26-line, 1,532-byte `AGENTS.md` directs it to read `.codex/orchestrator.md` before each task. The v37 `.codex/agents/orchestrator.toml` defined a depth-1 worker that could not delegate. Coder, tester, and reviewer ship as TOML files. At the time, architect and technical lead were generated at first contact. Rule counts stayed at 25 and 23. See §16.

### v37

- **Part A** applied 12 portable first-contact findings. These covered the declared-scope green light and two scope axes, Requested scope, Clearing confusion, applied or deferred `improve` verdicts, checking the workflow against the roster after changes, effective permissions, measurement when sources conflict, cross-file evidence, backups before editing untracked files, reading back generated definitions, and opening with the first-contact steps. Rule counts rose from 24 to 25 in the definition and 22 to 23 per prompt.
- **Part B** defined the new-project path. The user selects the stack, agrees on the work-definition system and workflow, and approves the roster derived from the stack. The architect defines and verifies requirements and architecture before the first code. The project's instruction file stays under 200 lines at creation. Rule counts stayed at 25 and 23. See §4.

### v36

Added **PER-BATCH TEAM CHECK** in definition §13 and **CHECK THE TEAM BEFORE EACH BATCH** in both prompts. Rule counts rose from 23 to 24 in the definition and 21 to 22 per prompt.

## Codex integration notes

- A sub-orchestrator runs at depth 1. It plans its front, writes briefs, and combines evidence. The principal dispatches the workers and passes their results back. The design allows one principal and at most one escalation level.
- Workers inherit the session's sandbox and approval policy. Read-only roles such as reviewer and architect declare that restriction in their prompts.
- Since v42, each bundle includes base definitions for the architect and technical lead. First contact specializes them and creates project instances after approval.
- Merge the bundled `AGENTS.md` template into the project's existing instructions.

## Open verification

The report left the live smoke test with David. The OpenCode guide was synchronized separately, with its 907-line v46 prompt verified byte for byte against the bundle. Section 16 records the remaining items. Codex skill loading by ID at depth 1 was unverified, `managing-roster` relied on mandatory read-back, semantic conformance required human judgment, and the overdue periodic evaluation remained open on the original project. There was no live model run for this version.
