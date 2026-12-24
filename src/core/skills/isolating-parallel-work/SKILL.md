---
name: isolating-parallel-work
description: "Choose and record the checkout mode before each delegation batch. Use the integration checkout for read-only or serial work. For independent parallel writers, verify that each can use a separate Git worktree from the same commit and that cleanup requires user authorization. Delegate the worktree lifecycle to an approved integrator."
---

# Isolating parallel work

## Choose the mode before dispatch

The principal owns the live `PLAN.md` in the integration checkout. Before each batch, append its ID, mode (`shared` or `isolated`), writers, reason, and expected setup and integration cost in §10. Reassess and append a new decision if the batch changes. Tier 0 and Tier 1 use the existing project plan for this record.

Use the integration checkout for read-only batches, a single writer, and serial work. If two or more writers can work at the same time on independent, disjoint fronts, default to one worktree per writer when preflight passes and the time saved justifies preparation and integration. Serialize writers in the integration checkout when fronts overlap, depend on one another, or cost more to isolate. Record the failed check or tradeoff. Keep the applicable plan, workflow and roster gates in either mode.

Verify an existing isolated front in its recorded checkout, and send repairs there to its owning coder. Record these batches against the existing front.

## Preflight

The principal first checks whether isolated mode is feasible and worth the cost. Use a normal read-only tester brief for Git and environment checks. Check each item that applies before approving preparation. A preliminary check can identify an available launch route. The actual placement and environment are confirmed against prepared worktrees below. None of these operations widens the fixed-brief class from the briefing skill.

1. Check Git and worktree availability, the integration checkout and its current branch, and resolve `HEAD` to a full commit ID. Use that commit for every new front. Check the index and working tree for staged, unstaged, untracked and ignored files (for example, `git status --porcelain --ignored`) and for an in-progress Git operation. If a front needs an uncommitted change, or existing changes could interfere with setup or integration, use shared serial work. Keep unrelated changes, including the live plan and approval records, out of the front. Never stash, commit, reset or copy someone else's changes to make this check pass. Before merging, check again that the incoming changes cannot touch those local files.
2. Pick a distinct unused front branch and path for each writer. Check `git worktree list --porcelain` and the refs and directories before creating or reusing anything. A resumed front may reuse only its recorded worktree, branch and base once ownership and state are verified. Verify the role can use those paths under the active sandbox, all required Git operations are permitted, and the integration can preserve the project's existing local state.
3. Identify the project instructions, tools, versions, dependencies, setup and verification commands needed in each checkout. Check that the project has a reproducible setup for them, including any necessary ignored inputs, without copying credentials or adopting a different stack.
4. Compare the available launcher with the harness evidence in the `evaluate-team` skill. Identify a supported route that can bind a writer to a prepared worktree, use the requested base and retain it until authorized cleanup, including when the writer returns unchanged or fails. Do not prepare worktrees using a route with known automatic cleanup or uncertain retention.

For example, Claude Code's per-subagent isolation places an agent in a worktree, but built-in creation can use the default branch and built-in cleanup can remove a clean worktree when the agent returns. Use a project-supported launch that honors both the recorded base and retention, such as a verified project `WorktreeCreate` hook with suitable retention and permissions. The skill does not enable the hook. OpenCode session moves and Codex session worktrees do not by themselves prove child placement or retention.

If any required capability, permission, preparation, or role activation is unavailable, record the limitation and use shared serial work. If failure happens after launch, stop sending new isolated work, wait for the active writers to stop, and record and preserve their changes. Account for each pending diff before reassigning work, so a shared writer does not duplicate or conflict with a retained front. Pending cleanup does not block unrelated work.

## Prepare and assign

Once the feasibility checks pass and the batch selects isolated mode for preparation, record it as planned. Use `managing-roster` to generate and verify `integrator` if it does not already exist. Start from [the integrator proposal](assets/integrator-template.md). Delegate creation, preparation, integration and authorized cleanup to that role. Use a preparation brief with the intended integration checkout and exact front paths. The principal approves assignments and records their evidence. A sub-orchestrator may relay a brief and evidence for its own front under the applicable depth rules. The principal retains the checkout decisions and lifecycle delegation.

The integrator prepares one Git worktree per writer at the recorded base, using equivalent Git commands for the active shell (for example, `git worktree add -b <front-branch> <front-path> <base-commit>` when the path and branch are unused). Use a harness-specific creation route only if it produces the same recorded mapping and retention. Check the actual checkout root, branch, `HEAD`, status and setup. Confirm that the required tools and project files are available, that verification targets this checkout, and that setup-generated files are accounted for.

Before dispatching writers, confirm placement and effective tool paths on the actual launcher and role, through tool evidence or a read-only probe using the same launch route and depth. Check retention in the active configuration. A shell working directory alone does not prove where editing tools operate. Record the evidence and which restrictions are enforced versus instructed in the §9 matrix. Append the final mode and the observed path, branch and base for each front in integration `PLAN.md` §10. In shared mode, record the integration checkout and its current branch and commit when available.

Every coder brief carries the relevant live plan excerpt, exact owned paths relative to the assigned checkout, and the checkout identity. Place the writer there and confirm the identity through the launcher or a read-only probe before allowing edits. Use that checkout for all tools and return the diff, completed steps and any deviations to the orchestrator. An older tracked copy of `PLAN.md` may be present in a worktree. Do not use it as live state, update it or include it in a front's changes. Treat roster approval files and front worktree metadata as outside the coder's product scope.

## Verify and integrate

1. After each writer finishes, verify its exact diff, scope, current Git status, and the agreed tests and review from that checkout. If the coder cannot commit, the integrator records the approved changes using explicit paths once the writer has stopped. Verify the resulting commit matches the reviewed diff. Record the verified front tip and the relevant test and review evidence in §10. A failing front returns to its coder.
2. The integrator integrates one verified front at a time at the recorded integration tip. Recheck the expected branch, tip, worktree status and incoming paths. Use `git merge --no-overwrite-ignore` to protect ignored files and record the rollback or abort procedure before merging. Use the tester to verify the merged result in the integration checkout and have the principal re-verify the evidence before accepting the integration or taking the next front. Re-run the agreed combined checks against the final merged result. For every check, record the checkout, resulting commit, exact command and result. If a merged check fails, retain both the front and the integration evidence and use the agreed rollback or repair procedure before proceeding with dependent integration.
3. If a merge conflicts, report the conflicting paths, exact integration tip, front tip and diagnostics. Abort an in-progress merge before handing control back, and verify that the integration checkout is back at its prior state. The principal sends the conflict to the coder who owns the affected front. Preserve the original front tip. The integrator can prepare a clean checkout at the current integration tip so the author can reconcile the affected changes there and return a new diff. The coder may only resolve within the approved scope. Re-verify the revised front and retry serially. The integrator performs Git operations and does not choose a product-code resolution.

## Retain and clean up

Retain each worktree until its integrated result is verified or the user authorizes discarding that front. Before any cleanup, the principal records explicit user authorization for the listed paths and branches with their disposition. Approval to start a batch or merge it does not authorize cleanup. The integrator checks the worktree and branch against the record, confirms no writer is active, and accounts for untracked and ignored inputs and outputs as well as tracked edits. Non-forced removal can delete ignored files. Report and retain any unaccounted-for files without removing the worktree. Use non-forced removal for integrated, clean work once the authorization accounts for any ignored files that will be removed. A discard approval must cover all local files or branch history that would be lost. Remove the branch only when its removal is authorized and supported by the recorded disposition. Record actual removal or retention in §10. Leave unauthorized or uncertain worktrees available for resumption.

For destructive cleanup, match the requested operation, canonical checkout
path, branch and observed state to an independent operator or platform
authorization. Record its reference in the plan as evidence. A matching
plan row alone does not authorize deletion. If a target or its state changes,
obtain a fresh decision. Retain worktrees when authorization cannot be verified.
