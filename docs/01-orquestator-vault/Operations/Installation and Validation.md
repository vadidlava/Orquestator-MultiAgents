---
title: Installation and Validation
tags:
  - orchestrator
  - installation
  - testing
---

# Installation and Validation

## One-command installation

Keep both public installers and their copyable commands in the
[README quick start](../../../README.md#quick-start). On macOS and Linux,
`curl` downloads `install.sh` and `sh` starts it. On Windows, `irm` downloads
`install.ps1` and PowerShell runs it under the local execution policy. Run
the relevant block from the project root with an authenticated GitHub CLI
from a trusted source and Python 3.12 or later.

Each block resolves the stable tag once and downloads the launcher into a
temporary directory. It verifies the immutable release asset, checks the
attestation for the official repository and release workflow at that tag,
then compares the downloaded bytes with the digest for the named asset.
The first failed check stops execution. The launcher offers Codex, OpenCode,
and Claude Code, verifies the selected ZIP from the same tag before extraction,
then uses the shared standalone installer. The quick start applies the install
after harness selection.

## Preview and automation

To preview and then apply the same release, pin a published `vX.Y.Z` tag in both
runs. On macOS and Linux, replace the `tag=$(gh api ...)` assignment with
`tag=vX.Y.Z`. On Windows, replace the `$Tag = gh api ...` assignment with
`$Tag = 'vX.Y.Z'` and replace the first `if` condition with
`$Tag -cnotmatch '\Av(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\z'`.
Keep the same tag throughout download, verification, and launcher execution.

In the last installer invocation, add `--dry-run` on macOS and Linux or
`-DryRun` on Windows. Remove the flag when ready to apply. For unattended
installation, also pass `--harness codex` or `-Harness codex`, using `opencode`
or `claude-code` as needed.

## Upgrades and conflicts

The preview shows installed and target versions. The manifest at
`.orquestator/<harness>.json` stores managed file hashes and version. The
installer preserves project plans, handoffs and local edits, and reports
conflicts and retired files. To return to a previous verified release, pin its
tag and inspect the preview for compatibility. To replace a faulty immutable
release, publish a corrected version under a new tag.

## Publishing a release

1. Set the package version in `scripts/bundles/_version.py` and review the
   resulting commit on `main`.
2. Use a protected `vX.Y.Z` tag and dispatch the verified release workflow on
   that tag. Its read-only verification runs the three-platform CI matrix.
3. Build the wheel, three harness ZIPs and two launchers, verify their
   inventory and attest their provenance. The optional draft job uses the
   protected `release` environment and compares the uploaded bytes. Configure
   required reviewers and prevent self-review before enabling draft staging.
4. A maintainer checks immutable releases are enabled and confirms the draft
   inventory and tag. Publish the verified draft after separate authorization.

## Source testing

From the source checkout, use an existing scratch project for CLI tests.

```sh
python3 -B -m scripts.cli init --harness codex --target /path/to/scratch-project
```

Use `codex`, `opencode`, or `claude-code`. Add `--dry-run` to preview. Run the same command again after applying and check for zero changes.

From `develop`, run the suite and build all three ZIPs.

```sh
python3 -B -m unittest discover -s scripts/tests
python3 scripts/build.py
```

The suite checks CLI and ZIP parity, reinstall and conflict behavior,
verification failures, option forwarding, and harness selection in
non-interactive shells.

## ZIP testing and manual distribution

`python3 scripts/build.py` produces `dist/orquestator-codex.zip`, `dist/orquestator-opencode.zip`, and `dist/orquestator-claude-code.zip`. Use `--harness` to build one ZIP.

From the extracted ZIP, run the first command to preview and the second to apply.

```sh
python3 install.py --target /path/to/scratch-project
python3 install.py --target /path/to/scratch-project --apply
```

Use a separate scratch project for each harness. Shared templates with different content cause an installation conflict when two adapters target the same project. Project state lives in `PLAN.md` and `HANDOFF.md`.

## Native harness verification

Use a fresh temporary Git project per harness and record its OS, harness
version, installed artifact version, and effective permission profile.
Use synthetic tasks and files, a read-only verified validator bundle where
required, and an isolated executor with no production credentials.

1. Install the chosen ZIP. Start the harness in the scratch project and
   complete first contact. Record whether the installed role resolves by name,
   its effective constraints, and the OS and model the harness exposes.
2. Execute a registered validator on a synthetic plan and verify its evidence.
   Confirm the configured boundary rejects an out-of-scope read or edit and an
   unapproved validator request before execution.
3. Run the reviewer → orchestrator → tester handoff. Confirm that a matching
   reviewed revision passes and a superseded report stays open.
4. Confirm that an unapproved privileged role or destructive operation
   stays pending. When isolation cannot be verified, confirm that work can
   continue with serialized writes in the approved checkout.
5. Record checks per harness as observed, unavailable, or not run. Keep these
   live checks separate from credential-free GitHub CI.

## Recorded evidence

### December 23, 2026 verified installation changes

- The local Python 3.14 suite passed 26 tests with three PowerShell cases skipped.
  Each built ZIP passed preview, installation, and zero-change reapplication.
  The final wheel built offline and installed in a temporary environment.
- The POSIX launcher was checked against actual ZIPs with synthetic download and
  verifier responses. Native Windows, hosted CI, public release attestations,
  and authorized draft staging remain to be verified.
- Codex CLI 0.180.0 failed to initialize its app client in the managed sandbox.
  OpenCode 2.6.4 started with temporary app data, but the test returned no
  evidence of native tester delegation. Claude Code was unavailable. These
  results do not establish the active harness permission boundaries.

### Previous release evidence

- Commit `d64d0cd` passed all 14 automated tests. On macOS, the piped shell script installed Codex interactively, and the piped PowerShell script installed OpenCode interactively. A separate scratch project was used for the PowerShell preview.
- During earlier package tests, Codex loaded its managed startup instructions and OpenCode discovered its generated agents.
- [[Inbox#Known follow-ups]] tracks release, platform, and live delegation work.

### December 19, 2026 verification

- All 14 tests passed on `develop`. The work-system validator accepted `plan-section0-pass.md` and rejected `plan-section0-no-link-fail.md` with the expected missing-link message.
- Each ZIP previewed and applied 161 changes in its scratch project, then reported zero on reinstall. Its runtime and packaging code matched local `main` at `d64d0cd`.
- On macOS, `install.sh` for Codex and `install.ps1` for OpenCode passed preview, installation, and reinstall using `uv` with a local `main` mirror at `d64d0cd`. Both scratch directory names contained spaces.
- Before release, both public URLs returned HTTP 404. GitHub showed protected `main` at `93186e7`, before the installers were merged.
- The test machine had no Windows VM in UTM, so native Windows testing remained open.

#### Startup delegation in Codex

Codex CLI 0.179.0 read `AGENTS.md`, the orchestrator prompt, and `.codex/agents/tester.toml`. Selection by name returned `unknown agent_type 'tester'`, including in a recorded session with the usual Codex configuration and a trust override for the scratch project.

In a separate run, the orchestrator supplied the installed `tester` instructions in a subagent brief. The subagent ran one read-only command.

```sh
python3 -B .agents/skills/detecting-work-system/scripts/check-work-system.py .agents/skills/detecting-work-system/scripts/fixtures/plan-section0-pass.md
```

The subagent returned exit code `0` and confirmed the OpenSpec link and the agreed `develop` workflow. Dispatch, execution, and evidence return were observed. Native role selection and full first-contact completion remained open. [Codex subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents)

#### Startup delegation in OpenCode

In another scratch project, `orchestrator` called `subagent` with the installed `tester` by name and sent a fixed read-only brief. The tester ran the same command with exit code `0`. The orchestrator returned the literal output.

```text
OK: section 0 links the work system (framework: OpenSpec); workflow states: develop=agreed version 1 approved on 2026-12-09, document=none; task work type: develop; governing workflow: develop (agreed version 1 approved on 2026-12-09)
```

The test covered startup dispatch, validator execution, and evidence return. The complete first-contact flow remained open.

### Validation from public URLs

After PR #1 merged, both URLs returned HTTP 200. The downloaded scripts matched the release branch at `d64d0cd` byte for byte. `uv` built the package from merge commit `241ee81`.

On macOS, `install.sh` for Codex and `install.ps1` for OpenCode ran with an explicit harness in separate scratch projects. PowerShell was version 7.6.11. Each preview reported 161 changes and left the directory empty. Each installation applied 161 changes, and the second application reported zero.

- **Codex**. Verified `AGENTS.md`, `.codex/orchestrator.md`, `.codex/agents/tester.toml`, `.agents/skills/briefing/SKILL.md`, and `.orquestator/codex.json`.
- **OpenCode**. Verified `.opencode/agents/orchestrator.md`, `.opencode/agents/tester.md`, `.agents/skills/briefing/SKILL.md`, and `.orquestator/opencode.json`.

Native Windows validation remains open. [PR #1](https://github.com/vadidlava/Orquestator-MultiAgents/pull/1)

### Claude Code development adapter

The ZIP installed 157 files and reported zero changes on reinstall. Claude Code 2.1.353 validated the agents and skills. Live delegation requires an authenticated session.

See [[Architecture]] for source paths and [[Inbox]] for follow-ups.
