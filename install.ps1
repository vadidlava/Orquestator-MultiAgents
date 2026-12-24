#Requires -Version 5.1
[CmdletBinding()]
param(
    [ValidateSet('', 'codex', 'opencode', 'claude-code')]
    [string] $Harness,

    [switch] $DryRun,

    [string] $Release = 'latest'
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
    if (-not (Get-Command git -CommandType Application -ErrorAction SilentlyContinue)) {
        throw 'Git must be available on PATH to install Orquestator from GitHub.'
    }

    if ($Release -ceq 'latest') {
        try {
            $latest = Invoke-RestMethod -Uri 'https://api.github.com/repos/vadidlava/Orquestator-MultiAgents/releases/latest' -UseBasicParsing -TimeoutSec 30
        } catch {
            throw "Could not resolve a stable GitHub release. Pass -Release vX.Y.Z to select a known version. $($_.Exception.Message)"
        }
        $Release = $latest.tag_name
    }
    if ($Release -cnotmatch '\Av(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\z') {
        throw 'Choose a release tag in the form vX.Y.Z.'
    }
    $sourceUrl = "git+https://github.com/vadidlava/Orquestator-MultiAgents.git@refs/tags/$Release"
    $arguments = @('--refresh', '--from', $sourceUrl, 'orquestator', 'init', '--harness', $Harness.ToLowerInvariant())
    if ($DryRun) {
        $arguments += '--dry-run'
    }

    $runner = Get-Command uvx -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    if (-not $runner) {
        $runner = Get-Command uv -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($runner) {
            $arguments = @('tool', 'run') + $arguments
        }
    }

    if ($runner) {
        & $runner.Source @arguments
        if ($LASTEXITCODE -ne 0) {
            throw "Orquestator exited with code $LASTEXITCODE."
        }
        return
    }

    $uvDirectory = Join-Path ([System.IO.Path]::GetTempPath()) ('orquestator-uv-' + [guid]::NewGuid().ToString('N'))
    $null = New-Item -ItemType Directory -Path $uvDirectory
    $previousInstallPath = $env:UV_UNMANAGED_INSTALL
    try {
        Write-Host 'Preparing a temporary copy of uv...'
        $env:UV_UNMANAGED_INSTALL = $uvDirectory
        $installer = Invoke-RestMethod -Uri 'https://astral.sh/uv/install.ps1' -UseBasicParsing
        & ([scriptblock]::Create($installer))

        & (Join-Path $uvDirectory 'uvx.exe') @arguments
        if ($LASTEXITCODE -ne 0) {
            throw "Orquestator exited with code $LASTEXITCODE."
        }
    } finally {
        $env:UV_UNMANAGED_INSTALL = $previousInstallPath
        Remove-Item -LiteralPath $uvDirectory -Recurse -Force
    }
}
