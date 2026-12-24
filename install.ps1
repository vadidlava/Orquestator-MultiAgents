#Requires -Version 5.1
[CmdletBinding()]
param(
    [ValidateSet('', 'codex', 'opencode', 'claude-code')]
    [string] $Harness,

    [switch] $DryRun,

    [string] $Release
)

& {
    if ($PWD.Provider.Name -ne 'FileSystem') {
        throw 'Run the installer from the project root in the file system.'
    }

    if (-not $Harness) {
        switch -Regex (Read-Host 'Choose a harness [1] Codex [2] OpenCode [3] Claude Code') {
            '^(1|codex)$' { $Harness = 'codex' }
            '^(2|opencode)$' { $Harness = 'opencode' }
            '^(3|claude-code)$' { $Harness = 'claude-code' }
            default { throw 'Choose 1 for Codex, 2 for OpenCode, or 3 for Claude Code.' }
        }
    }

    $ErrorActionPreference = 'Stop'
    if ($Release -cnotmatch '\Av(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\z') {
        throw 'Pass -Release vX.Y.Z with the tag used to verify this launcher.'
    }
    $gh = Get-Command gh -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    if (-not $gh) {
        throw 'Install GitHub CLI from a trusted source before running the launcher.'
    }

    $python = Get-Command python, python3 -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    if (-not $python) {
        throw 'Python 3.12 or later must be available as python or python3.'
    }
    & $python.Source -I -c 'import sys; sys.exit(sys.version_info < (3, 12))'
    if ($LASTEXITCODE -ne 0) {
        throw 'Python 3.12 or later must be available as python or python3.'
    }

    $repository = 'vadidlava/Orquestator-MultiAgents'
    $target = $PWD.ProviderPath
    $Harness = $Harness.ToLowerInvariant()
    $asset = "orquestator-$Harness.zip"
    $version = $Release.Substring(1)
    $installDirectory = & $python.Source -I -c 'import sys,tempfile; print(tempfile.mkdtemp(prefix=sys.argv[1]))' 'orquestator-install-'
    if ($LASTEXITCODE -ne 0 -or -not $installDirectory) {
        throw 'Could not create a temporary download directory.'
    }
    try {
        $archive = Join-Path $installDirectory $asset
        Invoke-RestMethod -Uri "https://github.com/$repository/releases/download/$Release/$asset" -UseBasicParsing -TimeoutSec 120 -OutFile $archive

        & $gh.Source release verify-asset $Release $archive --repo "github.com/$repository"
        if ($LASTEXITCODE -ne 0) {
            throw 'The archive could not be verified as an asset of the selected release.'
        }

        & $gh.Source attestation verify $archive --hostname github.com --repo $repository --signer-workflow "github.com/$repository/.github/workflows/release.yml" --source-ref "refs/tags/$Release"
        if ($LASTEXITCODE -ne 0) {
            throw 'The archive build attestation could not be verified.'
        }

        $releaseMetadata = & $gh.Source api --hostname github.com "repos/$repository/releases/tags/$Release"
        if ($LASTEXITCODE -ne 0) {
            throw 'Could not retrieve the assets for the selected release.'
        }
        $matchingAssets = @((($releaseMetadata -join [Environment]::NewLine) | ConvertFrom-Json).assets |
            Where-Object { $_.name -ceq $asset })
        if ($matchingAssets.Count -ne 1 -or $matchingAssets[0].digest -cnotmatch '\Asha256:[a-f0-9]{64}\z') {
            throw 'Could not determine the digest of the named release asset.'
        }
        $expectedDigest = $matchingAssets[0].digest

        $bundle = Join-Path $installDirectory 'bundle'
        @'
import hashlib
import json
import sys
from zipfile import ZipFile

archive, destination, harness, version, expected_digest = sys.argv[1:]
with open(archive, "rb") as data:
    digest = "sha256:" + hashlib.file_digest(data, "sha256").hexdigest()
    if digest != expected_digest:
        sys.exit("The ZIP digest does not match the expected release asset.")
    data.seek(0)
    with ZipFile(data) as bundle:
        metadata = json.loads(bundle.read("bundle.json"))
        if (
            not isinstance(metadata, dict)
            or metadata.get("harness") != harness
            or metadata.get("version") != version
        ):
            sys.exit("The ZIP does not match the selected harness and release.")
        bundle.getinfo("install.py")
        bundle.extractall(destination)
'@ | & $python.Source -I - $archive $bundle $Harness $version $expectedDigest
        if ($LASTEXITCODE -ne 0) {
            throw 'Could not prepare the verified bundle.'
        }

        $arguments = @((Join-Path $bundle 'install.py'), '--target', $target)
        if (-not $DryRun) {
            $arguments += '--apply'
        }
        & $python.Source -I -B @arguments
        if ($LASTEXITCODE -ne 0) {
            throw "Orquestator exited with code $LASTEXITCODE."
        }
    } finally {
        Remove-Item -LiteralPath $installDirectory -Recurse -Force
    }
}
