# Repository Guidelines

## Project Structure

Orquestator MultiAgents packages a shared multi-agent design for Codex and OpenCode. The generator and installer use the Python standard library.

- `src/core/` contains the shared role instructions, skills, validators, fixtures, and project templates. Each skill lives in `skills/<name>/` with a `SKILL.md` entry point.
- `src/adapters/{codex,opencode}/` contains startup prompts, role fragments, and source files. The generator maps these files to each harness's project configuration paths during installation.
- `src/cli.py` implements `orquestator init`. The CLI and ZIPs share the definitions rendered by `src/build.py` and the installer in `src/install.py`. `src/tests/` covers both installation paths.
- Use `src/` as the source of truth, `docs/00-Preview/` for historical reference, and `dist/` for generated ZIPs. Git records changes to the definitions.

## Build and Test

- `python3 src/build.py` builds `dist/orquestator-codex.zip` and `dist/orquestator-opencode.zip`. Use `--harness codex` or `--harness opencode` to build one package, and `--out` to choose another output directory.
- `python3 -B -m unittest discover -s src/tests` runs the packaging and installer tests. Run `git diff --check` before submitting changes.
- To try the CLI from source, run `python3 -B -m src.cli init --harness codex --target /path/to/scratch-project`. Add `--dry-run` to preview the changes.
- For a smoke test, extract the affected ZIP and run `python3 install.py --target /path/to/scratch-project` from the extracted directory. Add `--apply` to install, then apply again to check that the installer reports zero changes.

Run the affected validator with passing and failing fixtures. For example, from `src/core/skills/detecting-work-system/`:

```sh
python3 scripts/check-work-system.py scripts/fixtures/plan-section0-pass.md
python3 scripts/check-work-system.py scripts/fixtures/plan-section0-no-link-fail.md
```

The first fixture should exit 0. The second should exit 1 and report the missing link. When a validation rule changes, add or update a focused fixture using a descriptive name ending in `-pass.md` or `-fail.md`.

## Style and Naming

Use four-space indentation and `snake_case` for Python functions and variables. Keep the generator, installer, and validators standard-library-only. Use lowercase, hyphenated names for skills and validator scripts. Preserve the existing language of each document. Regenerate both packages when changing shared definitions.

## Commits and Pull Requests

Use a short, descriptive commit subject such as `Validate workflow state in both bundles`. In the pull request, summarize the behavior change, identify the affected harnesses, list the tests you ran, and link the relevant issue when one exists.

Use `develop` for development, tests, and preview material. Promote runtime and packaging changes to `main` by selecting the relevant files or commits. Keep personal harness settings in the ignored root paths.
