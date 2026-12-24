import hashlib
import json
import os
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

REPOSITORY = Path(__file__).resolve().parents[2]
GITHUB_REPOSITORY = "vadidlava/Orquestator-MultiAgents"
POWERSHELL = (
    os.environ.get("ORQUESTATOR_TEST_POWERSHELL")
    or shutil.which("pwsh")
    or shutil.which("powershell")
)

MOCK_TOOLS = """
import json
import os
import shutil
import sys
from pathlib import Path

tool, *args = sys.argv[1:]
archive = Path(os.environ["ORQUESTATOR_TEST_ARCHIVE"])
tag = os.environ["ORQUESTATOR_TEST_RELEASE"]
asset = f'orquestator-{os.environ["ORQUESTATOR_TEST_HARNESS"]}.zip'
repo = "vadidlava/Orquestator-MultiAgents"
with open(os.environ["ORQUESTATOR_TEST_EVENTS"], "a") as events:
    events.write(json.dumps([tool, *args]) + "\\n")

if tool == "curl":
    assert args[-1] == f"https://github.com/{repo}/releases/download/{tag}/{asset}"
    output = Path(args[args.index("--output") + 1])
    assert output.name == asset
    shutil.copyfile(archive, output)
elif args[0] == "release":
    assert args[:3] == ["release", "verify-asset", tag]
    assert Path(args[3]).name == asset
    assert args[4:] == ["--repo", f"github.com/{repo}"]
    if os.environ.get("ORQUESTATOR_TEST_REJECT") == "release":
        sys.exit(17)
elif args[0] == "attestation":
    assert args[:2] == ["attestation", "verify"]
    assert Path(args[2]).name == asset
    assert args[3:] == [
        "--hostname", "github.com", "--repo", repo,
        "--signer-workflow", f"github.com/{repo}/.github/workflows/release.yml",
        "--source-ref", f"refs/tags/{tag}",
    ]
    if os.environ.get("ORQUESTATOR_TEST_REJECT") == "attestation":
        sys.exit(18)
elif args[0] == "api":
    assert args[:4] == ["api", "--hostname", "github.com", f"repos/{repo}/releases/tags/{tag}"]
    digest = os.environ["ORQUESTATOR_TEST_EXPECTED_DIGEST"]
    if len(args) == 4:
        name = os.environ.get("ORQUESTATOR_TEST_METADATA_ASSET", asset)
        print(json.dumps({"assets": [{"name": name, "digest": digest}]}))
    else:
        assert args[4:] == ["--jq", f'.assets[] | select(.name == "{asset}") | .digest']
        print(digest)
else:
    raise AssertionError(args)
"""

INSTALLER = """
import json
import os
import sys
from pathlib import Path

Path(os.environ["ORQUESTATOR_TEST_ARGUMENTS"]).write_text(
    json.dumps(sys.argv[1:]), encoding="utf-8"
)
"""


class LauncherFixtures:
    def setUp(self):
        workspace = TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.root = Path(workspace.name)
        self.target = self.root.joinpath("project with spaces").resolve()
        self.target.mkdir()
        self.arguments = self.root / "arguments"
        self.events = self.root / "events"
        self.archive = self.root / "fixture.zip"
        self.mock = self.root / "mock_tools.py"
        self.mock.write_text(MOCK_TOOLS, encoding="utf-8")
        self.environment = {
            **os.environ,
            "ORQUESTATOR_TEST_ARCHIVE": str(self.archive),
            "ORQUESTATOR_TEST_ARGUMENTS": str(self.arguments),
            "ORQUESTATOR_TEST_EVENTS": str(self.events),
            "ORQUESTATOR_TEST_MOCK": str(self.mock),
            "ORQUESTATOR_TEST_PYTHON": sys.executable,
        }

    def prepare_asset(self, harness="codex", *, release="v0.2.0", metadata=None):
        with ZipFile(self.archive, "w") as archive:
            archive.writestr(
                "bundle.json",
                json.dumps(metadata or {"harness": harness, "version": release[1:]}),
            )
            archive.writestr("install.py", INSTALLER)
        digest = hashlib.sha256(self.archive.read_bytes()).hexdigest()
        self.environment.update(
            ORQUESTATOR_TEST_RELEASE=release,
            ORQUESTATOR_TEST_HARNESS=harness,
            ORQUESTATOR_TEST_EXPECTED_DIGEST=f"sha256:{digest}",
        )
        self.events.unlink(missing_ok=True)
        self.arguments.unlink(missing_ok=True)

    def read_events(self):
        if not self.events.exists():
            return []
        return [json.loads(line) for line in self.events.read_text().splitlines()]

    def read_install_args(self):
        args = json.loads(self.arguments.read_text())
        self.assertEqual(args[0], "--target")
        self.assertEqual(Path(args[1]).resolve(), self.target)
        return args[2:]


@unittest.skipUnless(os.name == "posix", "Requires a POSIX shell")
class ShellLauncherTests(LauncherFixtures, unittest.TestCase):
    def setUp(self):
        super().setUp()
        self.bin = self.root / "bin"
        self.bin.mkdir()
        self.environment.update(PATH=str(self.bin), TMPDIR=str(self.root))
        for tool in ("grep", "mktemp", "rm"):
            self.bin.joinpath(tool).symlink_to(shutil.which(tool))
        self.bin.joinpath("python3").symlink_to(sys.executable)
        for tool in ("gh", "curl"):
            script = self.bin / tool
            script.write_text(
                '#!/bin/sh\nexec "$ORQUESTATOR_TEST_PYTHON" -I "$ORQUESTATOR_TEST_MOCK" '
                f'{tool} "$@"\n',
                encoding="utf-8",
            )
            script.chmod(0o755)

    def launch(self, *arguments):
        return subprocess.run(
            ["/bin/sh", str(REPOSITORY / "install.sh"), *arguments],
            cwd=self.target,
            env=self.environment,
            capture_output=True,
            text=True,
            timeout=20,
        )

    def test_verified_asset_reaches_installer_in_each_mode(self):
        for harness in ("codex", "opencode", "claude-code"):
            for preview in (True, False):
                with self.subTest(harness=harness, preview=preview):
                    self.prepare_asset(harness)
                    options = ["--dry-run"] if preview else []
                    result = self.launch(f"--harness={harness}", "--release=v0.2.0", *options)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(self.read_install_args(), [] if preview else ["--apply"])
                    events = self.read_events()
                    self.assertEqual([event[0] for event in events], ["curl", "gh", "gh", "gh"])
                    self.assertEqual([event[1] for event in events[1:]], ["release", "attestation", "api"])
                    staging = Path(events[1][4]).parent
                    self.assertEqual(staging.parent.resolve(), self.root.resolve())
                    self.assertFalse(staging.exists())

    def test_requires_a_pinned_stable_release_before_downloading(self):
        self.prepare_asset()
        for tag in ("", "latest", "main", "v0.2.0-rc1", "v0.2.0\nmain"):
            with self.subTest(tag=tag):
                result = self.launch("--harness", "codex", f"--release={tag}")
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertFalse(self.events.exists())

    def test_rejects_unsupported_target_option_before_downloading(self):
        result = self.launch("--target", "other")
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("Run the installer from the project root", result.stderr)
        self.assertFalse(self.events.exists())

    def test_noninteractive_shell_requires_explicit_harness(self):
        result = subprocess.run(
            ["/bin/sh", str(REPOSITORY / "install.sh"), "--release", "v0.2.0"],
            cwd=self.target,
            env=self.environment,
            capture_output=True,
            text=True,
            start_new_session=True,
            timeout=20,
        )
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("pass --harness", result.stderr)
        self.assertFalse(self.events.exists())

    def test_missing_prerequisites_stop_before_network_calls(self):
        for tool, message in (("gh", "GitHub CLI"), ("python3", "Python 3.12")):
            with self.subTest(tool=tool):
                name = self.bin / tool
                disabled = name.with_suffix(".disabled")
                name.rename(disabled)
                try:
                    result = self.launch("--harness=codex", "--release=v0.2.0")
                finally:
                    disabled.rename(name)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(message, result.stderr)
                self.assertFalse(self.events.exists())

    def test_rejected_verification_never_runs_installer(self):
        for stage, code, last_event in (
            ("release", 17, "release"), ("attestation", 18, "attestation")
        ):
            with self.subTest(stage=stage):
                self.prepare_asset()
                self.environment["ORQUESTATOR_TEST_REJECT"] = stage
                result = self.launch("--harness=codex", "--release=v0.2.0")
                self.assertEqual(result.returncode, code, result.stderr)
                self.assertEqual(self.read_events()[-1][1], last_event)
                self.assertFalse(self.arguments.exists())
                self.assertEqual(list(self.target.iterdir()), [])
                self.assertFalse(list(self.root.glob("orquestator-install.*")))

    def test_wrong_asset_digest_or_bundle_metadata_stops_installation(self):
        for metadata in (
            {"harness": "opencode", "version": "0.2.0"},
            {"harness": "codex", "version": "0.1.0"},
            None,
        ):
            with self.subTest(metadata=metadata):
                self.prepare_asset(metadata=metadata)
                if metadata is None:
                    self.environment["ORQUESTATOR_TEST_EXPECTED_DIGEST"] = "sha256:" + "0" * 64
                result = self.launch("--harness=codex", "--release=v0.2.0")
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("does not match", result.stderr)
                self.assertFalse(self.arguments.exists())
                self.assertEqual(list(self.target.iterdir()), [])


@unittest.skipUnless(POWERSHELL, "Requires PowerShell")
class PowerShellLauncherTests(LauncherFixtures, unittest.TestCase):
    def launch(self, *, release="v0.2.0", preview=True, select=False):
        command = """
function Invoke-RestMethod {
    param($Uri, [switch] $UseBasicParsing, $TimeoutSec, $OutFile)
    & $env:ORQUESTATOR_TEST_PYTHON -I $env:ORQUESTATOR_TEST_MOCK curl --output $OutFile $Uri
    if ($LASTEXITCODE -ne 0) { throw 'Unexpected download' }
}
function Get-Command {
    param($Name, $CommandType, $ErrorAction)
    if ($Name -eq 'gh') {
        return [pscustomobject] @{ Source = {
            & $env:ORQUESTATOR_TEST_PYTHON -I $env:ORQUESTATOR_TEST_MOCK gh @args
        } }
    }
    [pscustomobject] @{ Source = $env:ORQUESTATOR_TEST_PYTHON }
}
function Read-Host {
    param($Prompt)
    return '3'
}
$options = @{ Release = $env:ORQUESTATOR_TEST_LAUNCH_TAG }
if ($env:ORQUESTATOR_TEST_PREVIEW -eq 'true') { $options.DryRun = $true }
if ($env:ORQUESTATOR_TEST_SELECT -ne 'true') { $options.Harness = $env:ORQUESTATOR_TEST_HARNESS }
& $env:ORQUESTATOR_TEST_INSTALLER @options
"""
        return subprocess.run(
            [POWERSHELL, "-NoProfile", "-NonInteractive", "-Command", command],
            cwd=self.target,
            env={
                **self.environment,
                "ORQUESTATOR_TEST_LAUNCH_TAG": release,
                "ORQUESTATOR_TEST_PREVIEW": str(preview).lower(),
                "ORQUESTATOR_TEST_SELECT": str(select).lower(),
                "ORQUESTATOR_TEST_INSTALLER": str(REPOSITORY / "install.ps1"),
                "TMP": str(self.root),
                "TEMP": str(self.root),
            },
            capture_output=True,
            text=True,
            timeout=30,
        )

    def test_verified_asset_reaches_installer_and_menu_is_preserved(self):
        for preview in (True, False):
            with self.subTest(preview=preview):
                self.prepare_asset("claude-code")
                result = self.launch(preview=preview, select=not preview)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(self.read_install_args(), [] if preview else ["--apply"])
                self.assertEqual(
                    [event[1] for event in self.read_events()[1:]],
                    ["release", "attestation", "api"],
                )

    def test_failed_attestation_and_wrong_asset_leave_project_untouched(self):
        self.prepare_asset("opencode")
        self.environment["ORQUESTATOR_TEST_REJECT"] = "attestation"
        result = self.launch()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("attestation could not be verified", result.stderr)
        self.assertFalse(self.arguments.exists())
        self.assertEqual(list(self.target.iterdir()), [])

        self.prepare_asset("opencode")
        self.environment.pop("ORQUESTATOR_TEST_REJECT")
        self.environment["ORQUESTATOR_TEST_METADATA_ASSET"] = "other.zip"
        result = self.launch()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("digest of the named release asset", result.stderr)
        self.assertFalse(self.arguments.exists())
        self.assertEqual(list(self.target.iterdir()), [])

    def test_invalid_release_never_downloads(self):
        self.prepare_asset()
        result = self.launch(release="latest")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Pass -Release vX.Y.Z", result.stderr)
        self.assertFalse(self.events.exists())


if __name__ == "__main__":
    unittest.main()
