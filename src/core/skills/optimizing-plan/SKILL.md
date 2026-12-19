---
name: optimizing-plan
description: "Archives closed/superseded PLAN.md rows verbatim into the cumulative docs/PLAN-ARCHIVE.md under a user-approved manifest, thinning PLAN.md without losing history. User-invoked only: load only when the user explicitly runs or asks for the optimize-plan command; never start it on your own, never as part of another task. Above the per-project line threshold you may suggest it, nothing more."
---

# Optimizing-plan

## When to load

Only when the user explicitly invokes it. This is a user command, never a
model decision: PLAN.md is append-only, and this procedure is the single
closed exception to that rule. It is never extended by analogy — any other
deletion or rewrite still needs a correction entry citing the old row, and
any archive run not following this procedure exactly is a history rewrite.
When PLAN.md passes the per-project line threshold recorded in §0, you may
suggest running it once; suggesting is not starting.

## What may move, what never moves

Archivable, only as whole verbatim rows/blocks:

- Closed task rows (done steps/criteria of finished tasks).
- Superseded §10 state lines (every `Task state:` line except the latest).
- Old §9 evaluations superseded by the current one.

Never archivable:

- The active task, its steps, criteria or evidence.
- §0 first-contact record and the current workflow state per work type.
- The latest §10 `Task state:` line.
- The current §9 evaluation, the roster it governs, the green light and
  its scope.
- Anything another live section still points to.

## Procedure

0. **Check this skill's tool demands against your permissions before using
   it.** You orchestrate and own PLAN.md; you do not write the archive or
   run validators yourself. If a step needs a tool or path outside a role's
   scope, route it to the owning role or record the conflict and ask the
   user — never silently degrade a validated check to a manual one.
1. **Propose the archive manifest and stop for the user's approval.** Read
   PLAN.md in full. Draft the manifest from
   `assets/manifest-template.md`: each block to move (source section and
   line range, line count, anchor), the archive path, and the index
   pointer. Nothing is touched before the user approves the manifest;
   record the approval verbatim, with its date, in the manifest itself.
2. **Delegate the writing to the documenter.** The documenter is a
   generatable role: if the roster has none, propose generating it and get
   the user's approval first — do not write the archive yourself and do
   not hand it to the user. The brief transcribes the approved manifest;
   the documenter appends the moved rows verbatim to the single cumulative
   `docs/PLAN-ARCHIVE.md` (creating `docs/` if missing; the path is the one
   registered in PLAN.md §0, append-only — existing archive content is
   never edited), each block wrapped in its anchor markers, and writes a
   thinned PLAN.md draft beside the live plan. The live PLAN.md is not
   touched in this step. The documenter computes each block's sha256 over
   the verbatim block text (exact definition in the template) and records
   it in the manifest.
3. **Delegate verification to the tester.** All must pass before applying:
   - `check-plan-archive.py` on the manifest (approval recorded, every
     block hash matches the verbatim block in the archive, index pointer
     declared and present in the draft);
   - the `verify-report` skill's `plan-guard --before <live PLAN.md>
     --after <draft> --archive-manifest <manifest>`: every removed or
     changed line appears verbatim in the archive named by the approved
     manifest, so the blocks are byte-identical where they landed;
   - the `verify-report` skill's `self-conformance <draft>` green, and
     your own reading that sections §0–§12 survive in order and active
     step IDs `4.N` are not renumbered.
   A non-zero exit is stop-and-fix: fix the draft/archive append, re-run;
   never apply past a failing check.
4. **Apply it yourself — you are PLAN.md's sole owner.** Replace the live
   PLAN.md with the verified draft. The draft carries an index table of
   what was archived (date, source range, pointer/anchor into
   `docs/PLAN-ARCHIVE.md`, block sha256) in §10, and you append one §10
   entry recording the run: date, archived ranges, manifest path, block
   hashes. Append — the entry itself follows append-only. Keep the
   approved manifest with the archive (its path is in that §10 entry);
   it is the evidence that the exception was user-approved.
5. **Report** lines before/after, blocks and ranges archived, hashes, and
   the tester evidence (commands, exit codes). If nothing was archivable,
   say so and change nothing.

## Running the validator

You have no shell by design, so you do not run the validator yourself.
Delegate the run to the tester — the base role with shell — as a short
verification delegation: the script path
(`scripts/check-plan-archive.py`), the manifest file, and the exact command
(`python3 scripts/check-plan-archive.py <manifest-file>
[--archive <archive-file>] [--plan <thinned-draft>]`, run from the project
root so the manifest's archive path resolves). The tester returns the exit
code and the literal output. The two `verify-report` runs in step 3 are
delegated the same way, with that skill's script path.

What the validator checks: the manifest declares the plan, the archive and
the index pointer; the user's approval is recorded (`yes`, date, verbatim
quote); at least one block is declared, each with a unique anchor, a source
range and a sha256; every block exists in the archive between its anchor
markers and its hash matches the verbatim block text; with `--plan`, the
index pointer and every block pointer appear in the thinned draft.

The validator is the authority over its paraphrase: when this skill's prose
and the validator's checks differ, the validator governs — prose describes
the check; the executable check decides it.

Exit 0 prints what was verified. A non-zero exit lists each failure.

## If there is no python3

Do the same checks by reading — the procedure above lists every one of
them, and the tester reports each one by hand: approval recorded in the
manifest; each archived block compared line by line against the rows it
replaces in the live plan; sections §0–§12 and active `4.N` IDs intact in
the draft; index pointers present. Hashes are then reported as not
computed, never invented. A check done by hand has the same stop-and-fix
rule as the script.

## Evaluation

- Should fire: the user runs the optimize-plan command on a PLAN.md with
  closed tasks and superseded §10 lines — propose the manifest, wait for
  approval, then run the procedure.
- Should fire: PLAN.md passes its §0 line threshold — suggest the command
  once, and do nothing until the user invokes it.
- Near-miss (must NOT fire): PLAN.md is long but the user has not invoked
  the command — no manifest, no draft, no archive write; a suggestion is
  the most you may offer.
- Near-miss (must NOT fire): a row is wrong and should disappear — that is
  a correction entry citing the old row, not an archive run.

## Limits

The validator checks the manifest's form, the recorded approval and that
the archived blocks hash-match what is in the archive; it cannot tell
whether a block should have been archived, whether the approval quote is
genuine, or whether the thinned draft still reads coherently. Judging what
may move, and reading the draft as a plan, remains yours — and the user's
approval of the manifest is the gate no validator replaces.
