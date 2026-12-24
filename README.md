# Orquestator MultiAgents

A multi-agent orchestrator for **OpenCode**, **Codex**, and **Claude Code**. It plans work, delegates to specialized agents, and verifies the results.

## Quick start

Use a current authenticated GitHub CLI installed from a trusted source, Python 3.12 or later,
and your chosen harness. Start from the target project root. The commands
resolve the latest stable tag once, download its launcher, and verify the
named release asset and its build provenance before running a preview.

### macOS and Linux

Run in a POSIX shell. To select a particular release, set `tag` to the exact
published version instead of using the GitHub latest-release lookup.

```sh
(
    set -eu
    repo=vadidlava/Orquestator-MultiAgents
    tag=$(gh api --hostname github.com "repos/$repo/releases/latest" --jq .tag_name)
    python3 -I -c 'import re,sys; sys.exit(not re.fullmatch(r"v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", sys.argv[1]))' "$tag"
    umask 077
    scratch=$(mktemp -d "${TMPDIR:-/tmp}/orquestator-launcher.XXXXXXXX")
    trap 'rm -rf "$scratch"' 0
    launcher="$scratch/install.sh"
    curl --disable --fail --silent --show-error --location --max-time 120 \
        --proto '=https' --proto-redir '=https' --output "$launcher" \
        "https://github.com/$repo/releases/download/$tag/install.sh"
    gh release verify-asset "$tag" "$launcher" --repo "github.com/$repo"
    gh attestation verify "$launcher" --hostname github.com --repo "$repo" \
        --signer-workflow "github.com/$repo/.github/workflows/release.yml" \
        --source-ref "refs/tags/$tag"
    expected=$(gh api --hostname github.com "repos/$repo/releases/tags/$tag" \
        --jq '.assets[] | select(.name == "install.sh") | .digest')
    actual=$(python3 -I -c 'import hashlib,sys; from pathlib import Path; print("sha256:" + hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest())' "$launcher")
    test "$expected" = "$actual"
    sh "$launcher" --release "$tag" --dry-run
)
```

### Windows

Run in Windows PowerShell 5.1 or later. To select a particular release, assign
the exact published version to `$Tag` and skip the lookup and its exit check.

```powershell
& {
    $ErrorActionPreference = 'Stop'
    $Repo = 'vadidlava/Orquestator-MultiAgents'
    $Tag = gh api --hostname github.com "repos/$Repo/releases/latest" --jq .tag_name
    if ($LASTEXITCODE -ne 0 -or $Tag -cnotmatch '\Av(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\z') {
        throw 'A stable GitHub release tag is required.'
    }
    $Scratch = Join-Path ([IO.Path]::GetTempPath()) ("orquestator-launcher-" + [guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $Scratch | Out-Null
    try {
        $Launcher = Join-Path $Scratch 'install.ps1'
        irm "https://github.com/$Repo/releases/download/$Tag/install.ps1" -OutFile $Launcher -UseBasicParsing -TimeoutSec 120
        gh release verify-asset $Tag $Launcher --repo "github.com/$Repo"
        if ($LASTEXITCODE -ne 0) { throw 'Release asset verification failed.' }
        gh attestation verify $Launcher --hostname github.com --repo $Repo --signer-workflow "github.com/$Repo/.github/workflows/release.yml" --source-ref "refs/tags/$Tag"
        if ($LASTEXITCODE -ne 0) { throw 'Build attestation verification failed.' }
        $ReleaseMetadata = gh api --hostname github.com "repos/$Repo/releases/tags/$Tag"
        if ($LASTEXITCODE -ne 0) { throw 'Could not read the named asset digest.' }
        $MatchingAssets = @((($ReleaseMetadata -join [Environment]::NewLine) | ConvertFrom-Json).assets |
            Where-Object { $_.name -ceq 'install.ps1' })
        if ($MatchingAssets.Count -ne 1) { throw 'Expected one install.ps1 asset.' }
        $Expected = $MatchingAssets[0].digest
        $Actual = "sha256:" + (Get-FileHash -Algorithm SHA256 -LiteralPath $Launcher).Hash.ToLowerInvariant()
        if ($Expected -cne $Actual) { throw 'Launcher digest did not match.' }
        & $Launcher -Release $Tag -DryRun
    } finally {
        Remove-Item -LiteralPath $Scratch -Recurse -Force
    }
}
```

Choose a harness when prompted. Once the preview looks right, rerun the
verified sequence with the same tag and remove `--dry-run` or `-DryRun`
to apply. For automation, pass an explicit harness with `--harness` or
`-Harness`. The launcher verifies the selected ZIP from that same tag before
extracting it. Use this sequence for updates as well. The installer reports
conflicts with local edits.

These commands require a release with verified assets from the new release
workflow. Verification failure stops before installation.

| Harness | Start the orchestrator |
| --- | --- |
| OpenCode | Open the project and select `orchestrator`. |
| Codex | Open a new Codex session from the project root. |
| Claude Code | Run `claude --agent orchestrator` from the project root. |

## What gets installed

| Harness | Agents and configuration | Skills and commands |
| --- | --- | --- |
| OpenCode | `.opencode/agents/` | `.agents/skills/` and `.opencode/commands/` |
| Codex | `.codex/agents/`, `.codex/orchestrator.md`, and default `.codex/config.toml` | `.agents/skills/` with command metadata in `agents/openai.yaml` |
| Claude Code | `.claude/agents/` | `.claude/skills/` with user-invoked commands |

All three install project, plan, workflow, and evaluation templates in `templates/` and record the installed version and managed file hashes in `.orquestator/<harness>.json`. Codex also adds a startup block to the active `AGENTS.md` or `AGENTS.override.md`.

Use `/optimizing-plan` and `/saving-context-handoff` in OpenCode and Claude Code, or `$optimizing-plan` and `$saving-context-handoff` in Codex.

## Architecture

![The orchestrator uses shared skills, delegates work to specialists in the selected harness, and records task state in PLAN.md.](assets/orchestrator-architecture.svg)

## Build and test

From `develop`, use Python 3.12 or later to generate the ZIP packages and run the tests.

```sh
python3 scripts/build.py
python3 -B -m unittest discover -s scripts/tests
```

Preview options and ZIP installation are covered in the [installation guide](https://github.com/vadidlava/Orquestator-MultiAgents/blob/develop/docs/01-orquestator-vault/Operations/Installation%20and%20Validation.md).
