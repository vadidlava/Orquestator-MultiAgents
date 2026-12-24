---
name: managing-roster
description: "Creates, modifies or deletes project subagent definitions with user approval. Records the approved revision beside the live plan and checks the active definition before delegating to a generated or modified role. Triggers: new role, change or remove a role, verify role approval. Roster evaluation and changes to the orchestrator itself follow their own procedures."
---

# Managing-roster

## When to load

Load this skill to create, modify, or delete a subagent definition, or to
verify approval for a generated or locally modified role. A roster change
follows a team evaluation (see `evaluate-team`). Ordinary delegation to an
unchanged bundled or built-in role uses the usual delegation checks.

## Procedure

0. **Check this skill's tool demands against your permissions before using it.**
   This skill asks you to write or delete agent definition files. If a write
   or a delete requires a tool or a path outside your permission scope, do not
   silently degrade to an unverified change: route it through the role that
   owns that scope, or record the conflict and ask the user.
1. **Propose a concrete role.** Use `assets/agent-definition-template.md`
   for the complete proposal: name, precise description, instructions,
   least-privilege permissions, step limit, and the full definition as it
   will be installed in the selected harness. Include the project need and
   intended workflow stages. For each restriction, state whether it is
   harness-enforced, prompt-instructed, inherited-from-parent, or a
   combination. Include the user approval gate for worktree cleanup when
   proposing an integrator. Provide an instructional step limit whenever
   the harness lacks a native one.
2. **Get the user's approval for this revision.** Obtain approval before
   creating or changing the active definition. On proposing a new revision,
   append `- Role approval (<role>): pending` in `PLAN.md` §9 to suspend
   delegation to that role. Save the exact approved proposal in
   `roster-approval-<role>-v<N>.md` alongside the live `PLAN.md` in the
   integration checkout. Record when the user approved it and a message
   reference or short excerpt identifying their approval of that revision.
   Append a new §9 approval line in this form:
   `- Role approval (<role>): [revision <N>](roster-approval-<role>-v<N>.md)`.
   The last line for the role governs. Keep it in §9 when reevaluating or
   archiving the plan. Keep earlier lines and approval files as history.
   After rejection, keep delegation blocked until the
   user approves a revision or explicitly confirms restoring the previously
   approved definition. Record that decision before restoring its link.
   Deletion requires explicit user approval. Record the approval and
   append `- Role approval (<role>): retired` when retiring the role.
3. **Create or modify the active file.** Use one agent file per role under
   `.opencode/agents/<name>.md` in OpenCode, `.codex/agents/<name>.toml` in
   Codex, or `.claude/agents/<name>.md` in Claude Code. Announce the change
   and reason before applying it. Update the existing definition when its
   role stays the same.
4. **Verify approval before delegating.** Before the first delegation to
   a generated or locally modified role and after any role change, follow
   the current link from the integration plan. Confirm the active approval
   record and read the actual definition back field by field against the
   approved proposal: name, description, instructions, permissions, and
   step limit. Check the definition the harness will actually load, including
   effective permissions and any required reload. Use the validation route
   below before delegating. Withhold delegation to that role if the record
   is missing, the current revision is unapproved, or a field or the
   mechanical comparison differs. Correct the definition or get approval
   for a revised proposal before delegating. On resume, use the live plan
   and approval file as the source of the current revision.
   For a role that gains filesystem write, shell, connector, delegation, or
   other sensitive capabilities, require approval from an independent operator or
   platform for this exact harness, name, and revision. Obtain the digest with
   the roster validator's `--subject` mode, have the independent actor verify the
   definition and authorize that subject, then verify with `--approved-digest`
   obtained through that trusted channel. Independently verify that the approval
   covers the project and its effective grants as well. The digest covers the
   role definition and revision. A change to effective grants or checkout
   identity needs separate approval even if the definition digest is unchanged.
   A plan or approval file writable by
   the agent cannot supply that independent authorization. If approval cannot
   be verified, keep the elevated role pending. Repeat the check after revision
   changes.
5. **Record the result.** In the live plan, record the checked revision,
   active definition, effective restrictions, check mode, and evidence.
   Record the reason when the check is manual. Record why the
   role exists and which tasks use it in the plan and per-project file.
   For a deletion, record what was removed and why.
6. **Re-cross the agreed workflow against the roster.** After creating or
   deleting a role, check the workflow again against the new roster: every
   stage still has its role, no stage invokes a deleted agent, no new role is
   left without a stage that uses it.
7. **New agents inherit the same agnostic rules.** No hardcoded language,
   model provider or operating system — project specifics live in the
   per-project file, not in the new agent. Least privilege by default
   (read-only unless the role must write). An ordinary agent never launches
   other subagents; the only exception is a sub-orchestrator generated under
   the escalation rule (see the `escalating-fronts` skill).

## Validation

From the integration checkout, delegate this exact command as a read-only
class (a) fixed brief under `briefing`, using the installed script and live
plan:

```sh
python3 -I -S -B <verified-briefing-runner> --project <approved-project-root> roster PLAN.md <harness> <role>
```

Use `codex`, `opencode`, or `claude-code` as the harness. Use the tester
when it is an unchanged bundled role or already verified for its current
definition. If the tester is the role under review or is otherwise
ineligible, use an independent shell-capable role that is either an
unchanged bundled role or already verified for its current definition.
Keep all applicable tool and workflow permissions in force.

If no eligible executor or Python is available, the orchestrator uses
permitted read tools to do the same comparison manually. Verify the latest
approval link and record, then compare the complete active file with the
approved harness definition. Record the mode and evidence in the live plan.
If the evidence is inaccessible, withhold delegation to that role until it
can be checked. This read-back does not replace independent authorization
for an elevated role. A failed validator still requires correction and recheck.
See `VALIDATION.md` for the checks and fixtures.

## Evaluation

- Should fire: a task needs a data-migration specialist the base roster does
  not cover — propose the definition, record approval, create it, read it
  back, verify it, then delegate.
- Should fire: an existing coder no longer fits the project's conventions —
  edit its definition instead of duplicating it, announce the change.
- Should block: the generated role has no active approval link, or the
  active definition differs from the approved revision after a role change.
- Should fire: a generated role has served its purpose and overlaps another —
  delete it with explicit user confirmation and re-cross the workflow.
- Near-miss (must NOT fire): delegating a coding task to the existing coder,
  or evaluating whether the roster is right — that is ordinary delegation and
  the `evaluate-team` skill, not a roster change.

## Limits

The executable check compares the recorded snapshot with the active file.
The orchestrator still verifies the user's actual decision, the approved
revision, the five fields, and the harness's effective restrictions.
