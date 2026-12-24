# Repository Plan

Track changes to the Orquestator MultiAgents source repository here. The [change workflow](AGENTS.md#change-workflow) defines how the lead coordinates implementation, review, and verification.

Use one entry per task. Record its scope, owner, acceptance checks, and next step under the applicable heading. Capture decisions needed to resume and link the issue or pull request if one exists. For blocked work, record what must happen before it can resume. When a task is complete, move it to **Done** with a brief record of the review and verification.

## In Progress

### Audit remediation

Owner is the lead session. Implementation approved on 2026-12-23. The work spans Codex, OpenCode, and Claude Code. The [audit report](docs/01-orquestator-vault/Records/Orchestrator%20Security%20Audit.md) records the seven findings. The [remediation specification](docs/01-orquestator-vault/Records/Audit%20Remediation%20Plan.md) records the detailed tasks, paths, dependencies, and tests.

Baseline tag `checkpoint/before-audit-remediation-5036a070c767` points to `5036a070c7677624aa9ac1c68ad2cd1333c00794`. It captures the audited working files in a commit based on `4df949b25a4df4ce680b1c5ca9dcd9dc67aab27e` and serves as the parent of the remediation on `develop`. This checkpoint is separate from public releases. The snapshot passed 20 tests with two PowerShell cases skipped.

| Phase | Work and findings covered | Acceptance checks |
| --- | --- | --- |
| 1. Review and closure | Route report validation from the reviewer through the orchestrator to the tester. Apply review requirements to sensitive changes at any task size. Covers M2. | The reviewer can complete the handoff within its read-only role. Reports that fail validation return for correction. Closing a task requires passing evidence for the reviewed commit. |
| 2. Permissions, approvals, and context | Enforce role scope for files, shell, network, and connectors where the harness supports it. Bind sensitive approvals to the exact role revision or operation and verify them independently. Separate trusted instructions from evidence, redact sensitive content, and check fixed validator requests before dispatch. Covers H1, H2, and M1. | Check permitted and prohibited actions per harness. Reject missing, stale, or mismatched approvals and unregistered validators. Record effective enforcement and retain worktrees whose cleanup is awaiting approval. |
| 3. Engineering checks | Raise the proposed Python minimum to 3.12. Add CI for macOS, Linux, and Windows. Run separate live harness checks for native role selection, first contact, review handoff, and worktree fallback. Covers M3 and M4. | Test the minimum and current stable Python versions, native PowerShell, and all three packages. Verify preview, upgrade conflicts, CLI/ZIP parity, and a zero-change reapplication. Record live evidence and gaps by harness. |
| 4. Verified GitHub installation | Keep `curl` for macOS and Linux and `irm` for Windows. Download the versioned launcher to disk from GitHub and verify it before execution. The launcher verifies the chosen harness ZIP from the same release before extraction. Build and attest release assets from the reviewed tag and distribute them through an immutable release. Covers H3. | Verify an authorized launcher and ZIP for the expected repo, tag, asset, and workflow. An altered asset, mismatched version, or missing verifier stops before project writes. Preserve the harness selector, preview, and upgrade behavior. Test the three ZIPs and both launchers. |

The proposed public install requires GitHub CLI from a trusted channel and Python 3.12 or later. It retires automatic `uv` bootstrapping from that path. Release publication is a separately authorized step.

Implementation and local verification completed for the four phases. Operational acceptance remains pending:

- Phase 1: review reports are staged by the principal and validated through the tester. The template and validator bind the report to the tested commit and change digest, or the tested snapshot digest for a non-Git project.
- Phase 2: packaged role policies, the effective-permission profile, independent approval subject checks, and the typed validator entry point are in place. The gate checks its approved checkout and arguments before invoking a validator. The hosting environment must still provide the verified read-only package copy, confinement, and independent approval service.
- Phases 3 and 4: raised the Python floor to 3.12, added the three-platform CI matrix, and added the verified GitHub launcher and draft-release workflow. The launcher and package are verified before each is used, and the draft job checks that its environment requires independent reviewers. Publication remains separate.
- Independent technical and architecture reviews rechecked the fixes and reported no blocking findings for the locally verified path. The final suite had 26 passes and three PowerShell skips. All three ZIPs installed and reinstalled with zero changes, including their shipped roster fixtures and validator gate. Synthetic transport and verification checks exercised preview, apply, and reapply with the real ZIPs. The final wheel built offline and installed in a scratch environment. Workflow YAML, POSIX launcher syntax, and whitespace checks passed.
- Native verification: Codex CLI 0.180.0 could not initialize its in-process client inside the managed sandbox. OpenCode 2.6.4 started with temporary app directories, but the isolated delegation attempt returned no tester evidence. Claude Code, PowerShell, and GitHub CLI were unavailable locally. The [vault verification protocol](docs/01-orquestator-vault/Operations/Installation%20and%20Validation.md#native-harness-verification) describes what to recheck. Hosted CI, actual release attestation verification, and live role confinement remain unverified.

Next step: run the native harness protocol and hosted matrix from the reviewed changes, check immutable-release and draft environment settings, and verify the public download flow against an attested release when publishing is authorized.

## Queued

No other implementation tasks queued.

## Roadmap

The [feature roadmap](docs/01-orquestator-vault/Design/Feature%20Roadmap.md) tracks two future features. Both are pending feasibility and implementation approval.

- **Persistent memory.** Compare the current plan, handoff, and vault workflow with local SQLite and an isolated Rig prototype on the same synthetic cases. Measure recall after restart, relevance, latency, cost, and isolation across projects and roles. Adoption depends on measured value and integration cost.
- **Evidence-driven self-learning.** Evaluate after the memory feasibility work. Compare a fixed procedure with a versioned candidate derived from verified prior outcomes on held-out tasks. Require measurable improvement, a review decision, and rollback before activating a change. Rig remains a candidate for memory and evaluation components.

### Git checkpoints before implementation

Before the first implementation edit for a new feature, identify its verified committed baseline. Create an annotated `checkpoint/before-<feature>-<short-commit>` tag and record its name and full commit ID here. Keep `vX.Y.Z` for public releases. Preserve pre-existing local work and tags. See the [vault decision](docs/01-orquestator-vault/Records/Decisions.md#git-tags-before-new-features).

## Blocked

### Push `develop` and the audit checkpoint

The baseline checkpoint and remediation commits are local. The HTTPS push to `origin` could not obtain GitHub credentials, and the SSH retry was rejected for lack of an authorized key. Resume with GitHub write authentication for `vadidlava`, then push `develop` and the audit checkpoint tag atomically to `origin`.

## Done

### Clarify GitHub installation on each platform

The lead kept `install.sh` for macOS and Linux and `install.ps1` for Windows. The README provides a copyable install block for each platform covering all three harnesses. It starts the verified local launcher with `sh` or PowerShell after downloading it with `curl` or `irm`. The quick start applies the install after harness selection. The vault records the standing requirement to maintain both installers and explains preview, version pinning, unattended installs, and verification.

The independent technical review found no blocking issues. Both POSIX documentation checks ran the extracted README block and confirmed that it invokes the verified launcher with the selected tag. Invalid tags, download failures, release or attestation verification failures, and digest mismatches stopped before execution. The PowerShell block matched the previous verification sequence and invokes the documented apply mode. The suite passed 26 tests with three PowerShell skips. Documentation links and `git diff --check` passed. Native PowerShell and a published immutable release remain pending.

### Conditional worktree isolation for parallel writers

The lead implemented and verified the shared workflow for Codex, OpenCode, and Claude Code. The [worktree skill](src/core/skills/isolating-parallel-work/SKILL.md) records the batch decision and cost, checks the Git base, working state, occupied branches and environment, and directs each independent parallel writer to its own checkout when available. Failed preflight falls back to shared serial writes. The generated integrator prepares and merges verified fronts in order, returns conflicts to the owning coder, and handles cleanup after verified integration or approved discard with explicit user authorization.

The live product plan stays in the integration checkout, gives coders a current excerpt through their briefs and records each front's path, branch and base in §10. The [consistency matrix](src/core/templates/EVALUATION.md) records the isolation mode, effective enforcement, evidence and fallback. [Managing-roster](src/core/skills/managing-roster/VALIDATION.md) saves approved revisions beside the plan and compares the active harness definition before delegation to a new or changed role. Missing, pending, retired and mismatched approvals block that role.

- Technical and AI architecture reviewers rechecked the fixes and reported no remaining blocking findings. Scratch Git exercises covered a common base, occupied-branch refusal, serial merges and merged checks, conflict abort, preservation of live plan and roster records, ignored-file protection, and selective cleanup.
- Rebuilt all three ZIPs. Preview, apply and reapply passed in scratch projects. Reapplication had zero changes and preserved the active plan. Independent upgrade smokes from the previous source revision passed for all three harnesses.
- The suite passed 20 tests with two PowerShell cases skipped. All 12 managing-roster, 17 evaluate-team and two escalating-fronts fixtures gave their expected results. Roster definition comparisons were also checked against all three harness file formats. `git diff --check` passed.
- Native child placement, effective permissions and cleanup were not exercised end to end in live harness sessions. Claude Code documents native subagent isolation with configurable base and automatic removal in some cases. Codex and OpenCode per-child isolation remains unconfirmed. The workflow uses shared serial writes when the active harness cannot establish placement, the common base or authorized retention. [Claude Code worktrees](https://code.claude.com/docs/en/worktrees), [Codex worktrees](https://learn.chatgpt.com/docs/environments/git-worktrees), [OpenCode worktree tools](https://opencode.ai/docs/tools/#worktrees)

- Add persistent task tracking for source repository changes. The lead added the plan and integrated it with the change workflow. Technical and AI architecture reviews completed. Verified reciprocal links, status headings, and whitespace.
- Consolidate the audit remediation phases, feature feasibility work, and Git checkpoint decision in this plan. A read-only technical review confirmed coverage of the seven findings and verified local links, status, and whitespace on 2026-12-23.
