import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[2]
BRIEFING = ROOT / "scripts/validators/briefing/run-validator.py"
ROSTER_FIXTURES = ROOT / "src/core/skills/managing-roster/scripts/fixtures"
WORK_SYSTEM = ROOT / "src/core/skills/detecting-work-system/scripts/fixtures"


class ValidatorGateTests(unittest.TestCase):
    def run_gate(self, *args, checkout=ROOT, script=BRIEFING, approved=None):
        return subprocess.run(
            [sys.executable, "-I", "-S", "-B", str(script), "--project", str(approved or checkout), *args],
            cwd=checkout,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_installed_validator_runs_with_typed_arguments(self):
        with TemporaryDirectory() as tmp:
            checkout = Path(tmp)
            skills = checkout / ".agents/skills"
            gate = skills / "briefing/scripts/run-validator.py"
            validator = skills / "detecting-work-system/scripts/check-work-system.py"
            for source, target in (
                (BRIEFING, gate),
                (ROOT / "scripts/validators/detecting-work-system/check-work-system.py", validator),
                (WORK_SYSTEM / "plan-section0-pass.md", checkout / "PLAN.md"),
            ):
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, target)

            result = self.run_gate("work-system", "PLAN.md", checkout=checkout, script=gate)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("OK: section 0", result.stdout)

    def test_rejects_unknown_validators_and_outside_files(self):
        commands = (
            ("not-a-validator", "PLAN.md"),
            ("work-system", "../PLAN.md"),
            ("work-system", str(WORK_SYSTEM / "plan-section0-pass.md")),
            ("work-system", "PLAN.md", "--unexpected"),
        )
        for command in commands:
            with self.subTest(command=command):
                result = self.run_gate(*command)
                self.assertEqual(result.returncode, 2)
                self.assertNotIn("OK:", result.stdout)

    def test_validator_requires_the_approved_checkout(self):
        with TemporaryDirectory() as other_checkout:
            result = self.run_gate("work-system", "PLAN.md", approved=Path(other_checkout))
        self.assertEqual(result.returncode, 1)
        self.assertIn("does not match the approved project root", result.stderr)

    def test_report_must_match_the_tested_revision_and_change_digest(self):
        fixture_dir = Path("src/core/skills/reviewing-code/scripts/fixtures")
        revision = "1" * 40 + "+" + "2" * 64
        good = self.run_gate("review", str(fixture_dir / "review-revision-pass.md"), "--revision", revision)
        self.assertEqual(good.returncode, 0, good.stdout + good.stderr)
        stale = self.run_gate("review", str(fixture_dir / "review-wrong-revision-fail.md"), "--revision", revision)
        self.assertEqual(stale.returncode, 1)
        self.assertIn("must identify the exact reviewed revision", stale.stdout)

    def test_approval_digest_is_bound_to_the_revision(self):
        current = (ROSTER_FIXTURES / "plan-current-revision-pass.md").relative_to(ROOT).as_posix()
        reissued = (ROSTER_FIXTURES / "plan-reissued-revision-pass.md").relative_to(ROOT).as_posix()

        def compare(plan, *args):
            return self.run_gate("roster", plan, "opencode", "runtime-auditor", *args)

        subject = compare(current, "--subject")
        self.assertEqual(subject.returncode, 0, subject.stderr)
        digest = subject.stdout.strip()
        self.assertRegex(digest, r"^[0-9a-f]{64}$")
        accepted = compare(current, "--approved-digest", digest)
        self.assertEqual(accepted.returncode, 0, accepted.stderr)

        unchanged_definition = compare(reissued)
        self.assertEqual(unchanged_definition.returncode, 0, unchanged_definition.stderr)
        stale = compare(reissued, "--approved-digest", digest)
        self.assertEqual(stale.returncode, 1)
        self.assertIn("does not match the current role revision", stale.stderr)
