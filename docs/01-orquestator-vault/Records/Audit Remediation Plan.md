---
title: Audit Remediation Plan
goal: Close the seven Orquestator MultiAgents audit findings
version: "1"
date_created: 2026-12-22
last_updated: 2026-12-22
owner: Lead session
status: pending-approval
related: "[[Orchestrator Security Audit]]"
tags:
  - orchestrator
  - security
  - development
  - release
---

# Audit Remediation Plan

**Status: Proposal pending approval.** This proposal covers Codex, OpenCode and Claude Code, and keeps GitHub as the public distribution channel. macOS and Linux use `curl`. Windows uses `irm`. Both download an asset as a file before any package code runs.

The user approved saving this proposal in the vault. Implementation and publication require separate approval. See the [[Orchestrator Security Audit]] for the seven findings and evidence. Once approved, track implementation in the repository's `PLAN.md` and record installation decisions and observed harness results in the vault.

## 1. Requirements & Constraints

- **REQ-001**: Give each role only the filesystem, execution, network and connector access required for its assignment. Record the controls that the active harness enforces.
- **REQ-002**: Bind sensitive authorization to the specific role revision or operation and verify it against a source outside the executing agent's writable scope.
- **REQ-003**: Preserve the source and trust level of input through briefs, validator requests, reports and handoffs.
- **REQ-004**: Keep the principal as delegation owner and give the review report a working, independently verified return path.
- **REQ-005**: Require repeatable engineering checks on three operating systems and evidence of native role behavior before claiming harness support.
- **REQ-006**: Set Python 3.12 as the proposed minimum and test the current stable Python line.
- **REQ-007**: Distribute versioned launchers and all three ZIPs through immutable GitHub Releases. Verify the downloaded launcher before execution and the ZIP before extraction. Preserve version selection, preview, upgrade conflict handling and repeat-install behavior.
- **SEC-001**: The public route uses a separately installed GitHub CLI and Python. The launcher does not bootstrap a verifier or install uv. Unavailable or failed verification stops the install before extraction or project writes.
- **CON-001**: Keep the existing standard-library ZIP installer and its project payload. Preserve project-owned plan, handoff and local edits. Keep the product development and release branch split.
- **GUD-001**: Changes to prompts and roles receive independent technical and AI architecture review. Permission claims are reported as observed, documented or unverified.

## 2. Implementation Steps

### Implementation Phase 1

| Goal | Outcome |
|---|---|
| GOAL-001 | The principal can complete review through the tester while the reviewer stays read-only. |

| Task | Description | Completed | Date |
|---|---|---|---|
| TASK-001 | In `src/core/skills/reviewing-code/SKILL.md`, `src/core/orchestrator.md` and the Codex orchestrator, specify reviewer → principal → tester → principal. The reviewer returns report content. The principal authorizes a report artifact in task-scoped scratch space and delegates form validation. Return errors to the reviewer and require new validation after report edits. Pass the final disposition and tested commit to plan closure. Verify TEST-001. | | |
| TASK-002 | In both orchestrators, `src/core/templates/WORKFLOW.md` and `src/core/templates/PROJECT.md`, assign ownership of required checks and record the evidence on the reviewed commit. Treat changes to role definitions, permission rules, release handling, external integrations and sensitive data as reviewable at any task size. Require reason and owner for accepted findings. Verify TEST-001 and TEST-005. | | |

### Implementation Phase 2

| Goal | Outcome |
|---|---|
| GOAL-002 | The runtime applies role limits and independently confirms sensitive actions. |

| Task | Description | Completed | Date |
|---|---|---|---|
| TASK-003 | Reference the effective permission profile in `src/core/skills/evaluate-team/SKILL.md`, its templates, and `src/adapters/`. Document read/write roots, shell capability, network and allowed MCP tools for each role. Codex uses a separately confined read-only session when a reviewer or architect requires enforced separation. OpenCode uses explicit ordered action and directory restrictions. Claude Code uses tool allowlists plus project or managed controls for paths and shell. Run tester and integrator operations with scope appropriate to the task and without publication credentials. If the required boundary is unavailable, keep work that fits the effective permissions and hold the operation that needs the unavailable boundary. Use TEST-002. | | |
| TASK-004 | Extend `managing-roster`, `check-roster.py` and the worktree lifecycle instructions. Keep the plan link and snapshot comparison. For elevated roles, confirm the approved definition digest and harness against an independent approval, such as a required human review of the exact definition in a protected repository. For destructive cleanup or publishing, use an operator or platform authorization for the exact operation, target and observed state. Record reference, scope and result in the plan. A revised definition or changed target requires a fresh decision. Prefer an existing external approval mechanism and keep affected actions pending where none is available. Use TEST-003. Depends on TASK-003. | | |
| TASK-005 | In `briefing`, `saving-context-handoff`, the tester role and both orchestrators, mark user decisions, excerpts from untrusted sources, and observations separately. Redact sensitive data before transmission, storage or return of logs. Keep source references. The fixed-brief route accepts packaged validator identities, argument types and allowed paths, resolved before dispatch. Run through the confined executor defined in TASK-003. Confirm role authority and checkout after resuming a handoff. Use TEST-004. | | |

### Implementation Phase 3

| Goal | Outcome |
|---|---|
| GOAL-003 | Existing and new changes receive reproducible development and runtime verification. |

| Task | Description | Completed | Date |
|---|---|---|---|
| TASK-006 | Update `pyproject.toml`, release documentation and launcher prerequisite checks to Python 3.12. Announce the compatibility change and keep older published artifacts available for documented migration within their existing constraints. Use TEST-005. | | |
| TASK-007 | Add `.github/workflows/ci.yml` for PRs and integration branches. Use read-only repository permissions and no release credentials. Run the complete unit suite and affected validator fixtures on macOS, Linux and Windows with the minimum and current Python versions. Build each harness, install from CLI and ZIP in scratch projects, verify updates and conflicts, compare contents and assert zero changes on repeat apply. Execute the PowerShell route on Windows. Use TEST-005. Depends on TASK-006. | | |
| TASK-008 | Add a scratch end-to-end protocol and record harness versions in the vault. Exercise installed first contact, activation by name, lowest-scope execution, review handoff, approved and blocked operations, and worktree fallback. Keep live harness sessions separate from deterministic, credential-free PR checks. Add release evidence or record gaps explicitly per harness. Use TEST-006. Depends on TASK-001 and TASK-003–TASK-005. | | |

### Implementation Phase 4

| Goal | Outcome |
|---|---|
| GOAL-004 | Public installation downloads versioned GitHub assets and verifies both stages before execution. |

| Task | Description | Completed | Date |
|---|---|---|---|
| TASK-009 | Change `install.sh`, `install.ps1` and `scripts/tests/test_install_launcher.py`. Preserve the interactive harness selector and current explicit harness and preview options. Resolve a stable tag once if the user selects latest, then reuse the exact tag for every download and verification. The public instructions download the versioned launcher with `curl --output` or `irm -OutFile` to a fresh private temporary directory. Check the launcher with trusted local `gh` before executing it from disk. Check explicit repository, tag, expected asset name and build workflow. In POSIX instructions, gate each stage on the previous exit status. On Windows use terminating download errors and check the native verifier's exit code before invoking the local file. Preserve local PowerShell execution policy. The verified launcher downloads the chosen ZIP for that same tag and checks it as the named release asset and against the approved build provenance before extraction. Confirm the extracted bundle declares the expected harness and version before applying it. Use the existing local `install.py` and pass the project root as target. Local Python handles extraction and installation. Verification errors, missing prerequisites and a different version stop before project modification. Remove remote execution and automatic uv setup from the public route. Preserve the source CLI entry point. Use TEST-007 and TEST-008. | | |
| TASK-010 | Add `.github/workflows/release.yml` as a separately authorized release workflow. Build the wheel, exactly three ZIPs and the two launcher assets from the protected reviewed tag and check package metadata against it. Run the same required checks on that commit. Generate build attestations for assets with the expected repository, workflow and source ref. Attach the assets to a draft, verify the inventory, then publish under the repository's immutable-release setting. Restrict write and attestation permissions to the publishing job. Use TEST-007 and TEST-009. Depends on TASK-007 and TASK-009. | | |
| TASK-011 | Update `README.md`, the vault's `Operations/Installation and Validation.md`, `Records/Decisions.md` and `Inbox.md`, and repository `PLAN.md` after implementation. Document per-OS commands, existing CLI and Python prerequisites, explicit tag or pinned latest resolution, where the user gets the verifier, preview/apply, upgrade, and migration for automation using the previous raw-main commands. Stop advertising the former pipe-to-interpreter commands. Rollback selects a prior verified release and previews compatibility. If a published release is flawed, issue a corrected tag and publish the notice. Use TEST-009. Depends on TASK-009 and TASK-010. | | |

## 3. Alternatives

- **ALT-001**: The already-built ZIP can also be downloaded and verified directly for scripted deployments that select the harness in advance. The public walkthrough retains the OS launchers and their harness selector.
- **ALT-002**: Pinning only the package tag resolves version selection. A complete installation path also authenticates the launcher and the packaged payload before use.

## 4. Dependencies

- **DEP-001**: GitHub Releases with immutability enabled, build attestations and protected release tags. Check capability and permissions before attempting publication.
- **DEP-002**: GitHub CLI with `release verify-asset` and `attestation verify`, installed through an already trusted channel. Match the official repository, exact tag, and release workflow during verification.
- **DEP-003**: Locally installed Python 3.12 or newer for the proposed route. A native Windows runner for PowerShell checks. Isolated scratch environments for live harness verification.
- **DEP-004**: Human approval mechanisms independent of agent-writable files where elevated or destructive operations are enabled.

## 5. Files

- **FILE-001**: Both orchestrators, role instructions, harness configuration under `src/adapters/`, and shared workflow and evaluation templates.
- **FILE-002**: Shared skills `reviewing-code`, `briefing`, `managing-roster`, `evaluate-team`, `saving-context-handoff`, and `isolating-parallel-work` with affected validators and fixtures.
- **FILE-003**: `pyproject.toml`, `install.sh`, `install.ps1`, `scripts/build.py` as needed for release metadata, `scripts/tests/`, and the proposed CI and release workflows.
- **FILE-004**: `README.md`, repository `PLAN.md`, and the relevant vault notes for installation, decisions and follow-ups.

## 6. Testing

- **TEST-001**: Complete valid and rejected review reports through the principal and tester. The reviewer requests correction through the principal and never needs shell or subagent privileges. A failed required check prevents closure.
- **TEST-002**: In scratch projects verify permitted reads, assigned writes, expected tests, and denial of writes, shell commands or connector calls outside each role's approved scope. Record observed support by harness.
- **TEST-003**: Verify approval for an exact role revision or action. Missing, outdated and different-target approvals fail. A retained worktree remains available when cleanup lacks approval.
- **TEST-004**: Verify source and trust labels, redaction, and rejection of an unregistered validator, an out-of-scope path or an unexpected argument before execution. Use synthetic, non-sensitive inputs.
- **TEST-005**: CI checks package reproducibility and CLI/ZIP parity, upgrades preserving user files, preview without writes, conflict reporting and repeat install with zero changes. Run applicable checks on all three OSes, including native PowerShell.
- **TEST-006**: Exercise native role selection and the first-contact-to-review flow in each harness with synthetic data. Record any unavailable setup or runtime coverage explicitly.
- **TEST-007**: An attested launcher and ZIP from the requested tag install successfully on each platform. Both apply and preview paths use the exact tag reported by the public download step.
- **TEST-008**: A modified artifact, wrong repository, wrong tag or workflow, unavailable verifier or network failure stops the route. A failed launcher check prevents launcher execution. A failed ZIP check prevents extraction and leaves the target project intact.
- **TEST-009**: Verify asset and version parity for a draft and confirm the release checklist. Independent reviewers recheck fixes, run `git diff --check` and record closure evidence. Publication is an explicitly authorized step.

## 7. Risks & Assumptions

- **RISK-001**: Existing automation can still fetch earlier mutable URLs. Publish migration instructions and remove those commands from current guides. Earlier releases are documented according to the verification features they actually provide.
- **RISK-002**: Harness abilities vary by version and host settings. Record actual policy support before claiming enforced control, and keep sensitive actions unavailable unless their necessary controls are active.
- **RISK-003**: Users need a previously trusted verifier and a maintained Python version. Document both prerequisites and how verification errors surface.
- **RISK-004**: A compromised publishing account or workflow could produce trusted-looking output. Protect the tag and workflow, require human review and keep pull request permissions separate from publishing permissions.
- **ASSUMPTION-001**: The approved scope keeps the GitHub repository, three harness ZIPs, OS-specific download tools and existing install payload. The safe public route may change from a pipeline to explicit verification steps.

## 8. Related Specifications / Further Reading

- [[Orchestrator Security Audit]]
- [[Installation and Validation]]
- [[Inbox#Known follow-ups]]
- [OWASP — AI Agent and MCP Security](https://owasp.github.io/DevSecOpsGuideline/2-Process/2-2-Develop/2-2-5-AI-Agent-and-MCP-Security/)
- [NIST Secure Software Development Framework](https://csrc.nist.gov/pubs/sp/800/218/final)
- [Official Python support schedule](https://devguide.python.org/versions/)
- [GitHub release verification](https://docs.github.com/en/code-security/how-tos/secure-your-supply-chain/secure-your-dependencies/verify-release-integrity)
- [GitHub build provenance verification](https://cli.github.com/manual/gh_attestation_verify)
