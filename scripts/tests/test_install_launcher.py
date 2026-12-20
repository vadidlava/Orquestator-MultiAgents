import os
import shutil
import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

REPOSITORY = Path(__file__).resolve().parents[2]
REPOSITORY_URL = "https://github.com/vadidlava/Orquestator-MultiAgents"
SOURCE_URL = f"git+{REPOSITORY_URL}.git@refs/tags/v0.2.0"
RUNNER = '#!/bin/sh\nprintf "%s\\n" "$@" > "$ORQUESTATOR_TEST_ARGUMENTS"\nexit "${ORQUESTATOR_TEST_STATUS:-0}"\n'


@unittest.skipUnless(os.name == "posix", "Requires a POSIX shell")
class ShellLauncherTests(unittest.TestCase):
    def setUp(self):
        workspace = TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.root = Path(workspace.name)
        self.bin = self.root / "bin"
        self.bin.mkdir()
        self.arguments = self.root / "arguments"
        self.environment = {
            **os.environ,
            "PATH": str(self.bin),
            "TMPDIR": str(self.root),
            "ORQUESTATOR_TEST_ARGUMENTS": str(self.arguments),
        }
        self.write_executable(self.bin / "git", "#!/bin/sh\nexit 0\n")
        (self.bin / "grep").symlink_to(shutil.which("grep"))
        self.write_executable(
            self.bin / "curl",
            f"""#!/bin/sh
set -eu
for argument do endpoint=$argument; done
test "$endpoint" = '{REPOSITORY_URL}/releases/latest'
printf '%s\\n' "${{ORQUESTATOR_TEST_REDIRECT-{REPOSITORY_URL}/releases/tag/v0.2.0}}"
""",
        )

    def write_executable(self, path, contents):
        path.write_text(contents, encoding="utf-8")
        path.chmod(0o755)

    def launch(self, *arguments):
        return subprocess.run(
            ["/bin/sh", str(REPOSITORY / "install.sh"), *arguments],
            cwd=self.root,
            env=self.environment,
            capture_output=True,
            text=True,
        )

    def test_forwards_arguments_with_either_installed_uv_command(self):
        for name, prefix in (("uvx", []), ("uv", ["tool", "run"])):
            with self.subTest(name=name):
                runner = self.bin / name
                self.write_executable(runner, RUNNER)
                for harness in ("codex", "opencode", "claude-code"):
                    with self.subTest(harness=harness):
                        result = self.launch(f"--harness={harness}", "--dry-run")
                        self.assertEqual(result.returncode, 0, result.stderr)
                        self.assertEqual(
                            self.arguments.read_text().splitlines(),
                            [
                                *prefix,
                                "--refresh",
                                "--from",
                                SOURCE_URL,
                                "orquestator",
                                "init",
                                "--harness",
                                harness,
                                "--dry-run",
                            ],
                        )
                runner.unlink()

    def test_pinned_release_skips_lookup_and_rejects_invalid_tags(self):
        self.write_executable(self.bin / "uvx", RUNNER)
        self.write_executable(self.bin / "curl", "#!/bin/sh\nexit 99\n")

        result = self.launch("--harness", "opencode", "--release", "v0.1.0")

        self.assertEqual(result.returncode, 0, result.stderr)
        arguments = self.arguments.read_text().splitlines()
        self.assertIn(f"git+{REPOSITORY_URL}.git@refs/tags/v0.1.0", arguments)
        self.arguments.unlink()

        for tag in ("main", "v0.1.0-rc1", "v0.1.0\nmain", ""):
            with self.subTest(tag=tag):
                result = self.launch("--harness", "opencode", f"--release={tag}")
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertFalse(self.arguments.exists())

    def test_missing_release_does_not_install_from_a_branch(self):
        self.write_executable(self.bin / "uvx", RUNNER)
        self.environment["ORQUESTATOR_TEST_REDIRECT"] = f"{REPOSITORY_URL}/releases"

        result = self.launch("--harness", "codex")

        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("Could not resolve a stable GitHub release", result.stderr)
        self.assertFalse(self.arguments.exists())

    def test_target_option_stops_before_uv_runs(self):
        self.write_executable(self.bin / "uvx", RUNNER)
        for arguments in (("--target", "other"), ("--target=other",), ("--t", "other")):
            with self.subTest(arguments=arguments):
                result = self.launch("--harness", "claude-code", *arguments)
                self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
                self.assertIn("Run the installer from the project root", result.stderr)
                self.assertFalse(self.arguments.exists())

    def test_piped_script_without_terminal_requires_an_explicit_harness(self):
        self.write_executable(self.bin / "uvx", RUNNER)
        result = subprocess.run(
            ["/bin/sh"],
            input=(REPOSITORY / "install.sh").read_text(),
            cwd=self.root,
            env=self.environment,
            capture_output=True,
            text=True,
            start_new_session=True,
        )

        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn(
            "pass --harness with codex, opencode, or claude-code", result.stderr
        )
        self.assertFalse(self.arguments.exists())

    def test_bootstrap_keeps_uv_temporary_and_propagates_failure(self):
        for tool in ("sh", "mktemp", "rm", "mkdir", "cp", "cat"):
            executable = shutil.which(tool)
            self.assertIsNotNone(executable, tool)
            (self.bin / tool).symlink_to(executable)

        bootstrap = self.root / "bootstrap"
        runner = self.root / "runner"
        self.write_executable(runner, RUNNER)
        self.write_executable(
            bootstrap,
            """#!/bin/sh
set -eu
mkdir -p "$UV_UNMANAGED_INSTALL"
cp "$ORQUESTATOR_TEST_RUNNER" "$UV_UNMANAGED_INSTALL/uvx"
printf '%s\\n' "$UV_UNMANAGED_INSTALL" > "$ORQUESTATOR_TEST_BOOTSTRAP_PATH"
""",
        )
        self.write_executable(
            self.bin / "curl",
            """#!/bin/sh
set -eu
while [ "$1" != '--output' ]; do shift; done
test "$3" = 'https://astral.sh/uv/install.sh'
cat "$ORQUESTATOR_TEST_BOOTSTRAP" > "$2"
""",
        )
        bootstrap_path = self.root / "bootstrap-path"
        self.environment.update(
            {
                "ORQUESTATOR_TEST_BOOTSTRAP": str(bootstrap),
                "ORQUESTATOR_TEST_BOOTSTRAP_PATH": str(bootstrap_path),
                "ORQUESTATOR_TEST_RUNNER": str(runner),
                "ORQUESTATOR_TEST_STATUS": "17",
            }
        )

        result = self.launch("--harness", "codex", "--release=v0.2.0")

        self.assertEqual(result.returncode, 17, result.stderr)
        self.assertIn("Preparing a temporary copy of uv", result.stderr)
        self.assertEqual(
            self.arguments.read_text().splitlines()[-2:], ["--harness", "codex"]
        )
        uv_path = Path(bootstrap_path.read_text().strip())
        self.assertEqual(uv_path.parent.parent, self.root)
        self.assertFalse(uv_path.parent.exists())


POWERSHELL = shutil.which("pwsh") or shutil.which("powershell")


@unittest.skipUnless(POWERSHELL, "Requires PowerShell")
class PowerShellLauncherTests(unittest.TestCase):
    def test_forwards_latest_and_pinned_release_tags(self):
        command = """
function Invoke-RestMethod {
    param($Uri, [switch] $UseBasicParsing, $TimeoutSec)
    if ($env:ORQUESTATOR_TEST_RELEASE -or
        $Uri -ne 'https://api.github.com/repos/vadidlava/Orquestator-MultiAgents/releases/latest') {
        throw 'Unexpected release lookup'
    }
    [pscustomobject] @{ tag_name = 'v0.2.0' }
}
function Get-Command {
    param($Name, $CommandType, $ErrorAction)
    if ($Name -eq 'git') { return $true }
    if ($Name -eq 'uvx') {
        [pscustomobject] @{ Source = {
            $global:LASTEXITCODE = 0
            $args
        } }
    }
}
$options = @{}
if ($env:ORQUESTATOR_TEST_RELEASE) { $options.Release = $env:ORQUESTATOR_TEST_RELEASE }
& $env:ORQUESTATOR_TEST_INSTALLER -Harness claude-code -DryRun @options
"""
        with TemporaryDirectory() as workspace:
            for pinned in ("", "v0.1.0"):
                with self.subTest(pinned=pinned):
                    result = subprocess.run(
                        [POWERSHELL, "-NoProfile", "-NonInteractive", "-Command", command],
                        cwd=workspace,
                        env={
                            **os.environ,
                            "ORQUESTATOR_TEST_RELEASE": pinned,
                            "ORQUESTATOR_TEST_INSTALLER": str(REPOSITORY / "install.ps1"),
                        },
                        capture_output=True,
                        text=True,
                        timeout=20,
                    )
                    self.assertEqual(result.returncode, 0, result.stderr)
                    source = f"git+{REPOSITORY_URL}.git@refs/tags/{pinned or 'v0.2.0'}"
                    self.assertEqual(
                        result.stdout.splitlines(),
                        [
                            "--refresh", "--from", source, "orquestator", "init",
                            "--harness", "claude-code", "--dry-run",
                        ],
                    )

    def test_target_option_is_rejected_before_installation(self):
        with TemporaryDirectory() as workspace:
            result = subprocess.run(
                [
                    POWERSHELL,
                    "-NoProfile",
                    "-NonInteractive",
                    "-File",
                    str(REPOSITORY / "install.ps1"),
                    "-Harness",
                    "claude-code",
                    "-Target",
                    "other",
                ],
                cwd=workspace,
                capture_output=True,
                text=True,
                timeout=20,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Target", result.stderr)
            self.assertEqual(list(Path(workspace).iterdir()), [])


if __name__ == "__main__":
    unittest.main()
