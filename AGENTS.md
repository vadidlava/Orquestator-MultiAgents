# Repository Guidelines

## Project Structure

Orquestator MultiAgents packages a shared multi-agent design for Codex, OpenCode, and Claude Code. The generator and installer use the Python standard library.

- `src/core/` contains shared role instructions, skills, fixtures, and project templates. Each skill lives in `skills/<name>/` with a `SKILL.md` entry point.
- `src/adapters/{codex,opencode,claude-code}/` contains startup prompts, role fragments, and harness-specific files.
- `scripts/` contains the Python build, install, validation, and test code. Validators in `scripts/validators/` are packaged under their corresponding skills.
- `scripts/bundles/` renders the shared definitions and builds ZIPs. `scripts/build.py` is the source build entry point.
- `scripts/installer/` writes the project files for both `orquestator init` and the ZIP installer. `scripts/cli.py` defines the CLI, and `scripts/tests/` covers both installation paths.
- `install.sh` and `install.ps1` are the public launchers.
- Use `src/` for the maintained definitions, `docs/00-Preview/` for historical reference, and `dist/` for generated ZIPs.

## Change Workflow

Use this workflow for changes to this source repository. The lead session coordinates the work and owns the final diff.

Read [PLAN.md](PLAN.md) at the start of each project work session. The lead records requested tasks before implementation and updates the plan when scope, status, blockers, or next steps change. Before ending a session, record where to resume or capture the evidence that supports closing the task.

1. **Scope.** Record the requested behavior, affected harnesses, and acceptance checks in `PLAN.md`. Inspect the working tree before assigning edits.
2. **Implement.** For a change that benefits from delegation, spawn an implementation subagent with the scope, acceptance criteria, and files it owns. The lead may implement small changes directly.
3. **Review.** Once the diff is ready, spawn a separate technical reviewer. Also spawn an AI architecture reviewer when the change affects prompts, agent roles, delegation, context handoffs, tool permissions, or evaluation criteria. Give each reviewer the original request, the affected paths, and the checks to run. Resolve findings and ask the relevant reviewer to recheck material fixes.
4. **Verify.** Run the applicable checks below and `git diff --check`. Record the review outcome and verification evidence in `PLAN.md` before marking the task done. Report the changes, affected harnesses, test results, and any checks that could not run.

Use these role instructions when spawning subagents:

- **Implementation subagent.** Edit only the assigned files and preserve existing changes. Follow the repository guidelines and run focused checks. Return the files changed, check results, and open issues.
- **Technical reviewer.** Use a senior Python tooling maintainer profile with experience in packaging, installers, and harness configuration. Keep the working tree read-only. Compare the diff with the request and check behavior at the affected entry points, compatibility with existing installations, and harness coverage where applicable. Run relevant checks in a scratch directory if they write files.
- **AI architecture reviewer.** Use an AI engineer or architect profile with experience in multi-agent workflows and evaluation. Keep the working tree read-only. Check for conflicting instructions, clear ownership and delegation, sufficient handoff context, appropriate tool permissions, and explicit conditions for stopping or escalating. Check whether the evaluation criteria measure the intended agent behavior. Use representative success and failure scenarios and distinguish observed behavior from conclusions based on reading the instructions. Check affected harnesses when the behavior depends on their capabilities.

Both reviewers report findings in severity order with file and line references. If they find no issues, they list what they verified and any gaps in verification.

For documentation-only changes, check the diff and any commands or paths that changed. For installer or packaging changes, run the test suite and smoke-test the affected installation path in a scratch project. For validator changes, check both passing and failing fixtures.

## Build and Test

- `python3 scripts/build.py` builds `dist/orquestator-codex.zip`, `dist/orquestator-opencode.zip`, and `dist/orquestator-claude-code.zip`. Use `--harness` with `codex`, `opencode`, or `claude-code` to build one package, and `--out` to choose another output directory.
- `python3 -B -m unittest discover -s scripts/tests` runs the packaging and installer tests. Run `git diff --check` before submitting changes.
- To try the CLI from source, run `python3 -B -m scripts.cli init --harness codex --target /path/to/scratch-project`. Add `--dry-run` to preview the changes.
- For a smoke test, extract the affected ZIP and run `python3 install.py --target /path/to/scratch-project` from the extracted directory. Add `--apply` to install, then apply again to check that the installer reports zero changes.

Run the affected validator with passing and failing fixtures from the repository root. For example:

```sh
python3 scripts/validators/detecting-work-system/check-work-system.py src/core/skills/detecting-work-system/scripts/fixtures/plan-section0-pass.md
python3 scripts/validators/detecting-work-system/check-work-system.py src/core/skills/detecting-work-system/scripts/fixtures/plan-section0-no-link-fail.md
```

The first fixture should exit 0. The second should exit 1 and report the missing link. When a validation rule changes, add or update a focused fixture using a descriptive name ending in `-pass.md` or `-fail.md`.

## Style and Naming

Use English throughout the repository, including documentation, vault notes, diagram labels, comments, user-facing messages, and new file names. Keep explanations concise.

Use four-space indentation and `snake_case` for Python functions and variables. Keep the generator, installer, and validators standard-library-only. Use lowercase, hyphenated names for skills and validator scripts. Regenerate all three packages when changing shared definitions.

## Commits and Pull Requests

Write commit subjects and pull requests in English. In the pull request, summarize the behavior change, identify the affected harnesses, list the tests you ran, and link the relevant issue when one exists.

Use `develop` for development, tests, and preview material. Promote runtime and packaging changes to `main` by selecting the relevant files or commits. Keep personal harness settings in the ignored root paths.
