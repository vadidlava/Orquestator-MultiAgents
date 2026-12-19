import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest


REPOSITORY = Path(__file__).resolve().parents[2]
SOURCE_URL = "git+https://github.com/vadidlava/Orquestator-MultiAgents.git@main"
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

    def write_executable(self, path, contents):
        path.write_text(contents, encoding="utf-8")
        path.chmod(0o755)

    def launch(self, *arguments):
        return subprocess.run(
            ["/bin/sh", str(REPOSITORY / "install.sh"), *arguments],
            cwd=self.root, env=self.environment, capture_output=True, text=True,
        )

    def test_forwards_arguments_with_either_installed_uv_command(self):
        target = str(self.root / "project with spaces")
        for name, prefix in (("uvx", []), ("uv", ["tool", "run"])):
            with self.subTest(name=name):
                runner = self.bin / name
                self.write_executable(runner, RUNNER)
                result = self.launch("--harness", "opencode", "--target", target, "--dry-run")
                runner.unlink()
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(
                    self.arguments.read_text().splitlines(),
                    [*prefix, "--refresh", "--from", SOURCE_URL, "orquestator", "init",
                     "--harness", "opencode", "--target", target, "--dry-run"],
                )

    def test_piped_script_without_terminal_requires_an_explicit_harness(self):
        self.write_executable(self.bin / "uvx", RUNNER)
        result = subprocess.run(
            ["/bin/sh"], input=(REPOSITORY / "install.sh").read_text(),
            cwd=self.root, env=self.environment, capture_output=True, text=True,
            start_new_session=True,
        )

        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("pass --harness codex or --harness opencode", result.stderr)
        self.assertFalse(self.arguments.exists())

    def test_bootstrap_keeps_uv_temporary_and_propagates_failure(self):
        for tool in ("sh", "mktemp", "rm", "mkdir", "cp", "cat"):
            executable = shutil.which(tool)
            self.assertIsNotNone(executable, tool)
            (self.bin / tool).symlink_to(executable)

        bootstrap = self.root / "bootstrap"
        runner = self.root / "runner"
        self.write_executable(runner, RUNNER)
        self.write_executable(bootstrap, """#!/bin/sh
set -eu
mkdir -p "$UV_UNMANAGED_INSTALL"
cp "$ORQUESTATOR_TEST_RUNNER" "$UV_UNMANAGED_INSTALL/uvx"
printf '%s\\n' "$UV_UNMANAGED_INSTALL" > "$ORQUESTATOR_TEST_BOOTSTRAP_PATH"
""")
        self.write_executable(self.bin / "curl", """#!/bin/sh
set -eu
while [ "$1" != '--output' ]; do shift; done
test "$3" = 'https://astral.sh/uv/install.sh'
cat "$ORQUESTATOR_TEST_BOOTSTRAP" > "$2"
""")
        bootstrap_path = self.root / "bootstrap-path"
        self.environment.update({
            "ORQUESTATOR_TEST_BOOTSTRAP": str(bootstrap),
            "ORQUESTATOR_TEST_BOOTSTRAP_PATH": str(bootstrap_path),
            "ORQUESTATOR_TEST_RUNNER": str(runner),
            "ORQUESTATOR_TEST_STATUS": "17",
        })

        result = self.launch("--harness", "codex")

        self.assertEqual(result.returncode, 17, result.stderr)
        self.assertIn("Preparing a temporary copy of uv", result.stderr)
        self.assertEqual(self.arguments.read_text().splitlines()[-2:], ["--harness", "codex"])
        uv_path = Path(bootstrap_path.read_text().strip())
        self.assertEqual(uv_path.parent.parent, self.root)
        self.assertFalse(uv_path.parent.exists())


if __name__ == "__main__":
    unittest.main()
