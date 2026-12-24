import json
import os
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from scripts.bundles._version import __version__

SOURCE = Path(__file__).resolve().parents[1]
HARNESSES = ("codex", "opencode", "claude-code")


def run_python(script, *args):
    return subprocess.run(
        [sys.executable, str(script), *map(str, args)],
        capture_output=True,
        text=True,
        check=False,
    )


class PackagingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        workspace = TemporaryDirectory()
        cls.addClassCleanup(workspace.cleanup)
        cls.output = Path(workspace.name)
        result = run_python(SOURCE / "build.py", "--out", cls.output)
        if result.returncode:
            raise RuntimeError(result.stderr)

    def setUp(self):
        workspace = TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.workspace = Path(workspace.name)
        self.target = self.workspace / "project with spaces"
        self.target.mkdir()

    def archive(self, harness):
        return self.output / f"orquestator-{harness}.zip"

    def extract(self, harness):
        package = self.workspace / harness
        with ZipFile(self.archive(harness)) as archive:
            archive.extractall(package)
        return package

    def install(self, package, *, apply=False, expected_exit=0):
        args = ["--target", self.target]
        if apply:
            args.append("--apply")
        result = run_python(package / "install.py", *args)
        self.assertEqual(
            result.returncode, expected_exit, result.stdout + result.stderr
        )
        return result

    def test_build_is_reproducible(self):
        result = run_python(SOURCE / "build.py", "--out", self.workspace)
        self.assertEqual(result.returncode, 0, result.stderr)
        for harness in HARNESSES:
            original = self.archive(harness)
            self.assertEqual(
                original.read_bytes(), (self.workspace / original.name).read_bytes()
            )
            with ZipFile(original) as archive:
                self.assertNotIn("VERSION", archive.namelist())
                self.assertEqual(
                    json.loads(archive.read("bundle.json")),
                    {"harness": harness, "version": __version__},
                )

    def test_lf_and_crlf_sources_produce_identical_zips(self):
        for label, newline in (("lf", "\n"), ("crlf", "\r\n")):
            root = self.workspace / label
            for directory in ("src", "scripts"):
                shutil.copytree(
                    SOURCE.parent / directory,
                    root / directory,
                    ignore=shutil.ignore_patterns("__pycache__", ".DS_Store"),
                )
            shutil.copyfile(SOURCE.parent / "LICENSE", root / "LICENSE")
            for path in root.rglob("*"):
                if path.name == "LICENSE" or path.suffix in {
                    ".md", ".toml", ".yaml", ".txt", ".py"
                }:
                    path.write_text(
                        path.read_text(encoding="utf-8"), encoding="utf-8", newline=newline
                    )
            result = run_python(root / "scripts/build.py", "--out", root / "dist")
            self.assertEqual(result.returncode, 0, f"{label}: {result.stderr}")

        for harness in HARNESSES:
            with self.subTest(harness=harness):
                archive = f"dist/orquestator-{harness}.zip"
                self.assertEqual(
                    (self.workspace / "lf" / archive).read_bytes(),
                    (self.workspace / "crlf" / archive).read_bytes(),
                )

    def test_cli_init_installs_the_same_files_as_each_zip(self):
        for harness in HARNESSES:
            with self.subTest(harness=harness):
                project = self.target / harness
                project.mkdir()
                command = [
                    sys.executable,
                    "-B",
                    "-m",
                    "scripts.cli",
                    "init",
                    "--harness",
                    harness,
                ]
                environment = {**os.environ, "PYTHONPATH": str(SOURCE.parent)}

                preview = subprocess.run(
                    [*command, "--dry-run"],
                    cwd=project,
                    env=environment,
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(preview.returncode, 0, preview.stdout + preview.stderr)
                self.assertIn("planned", preview.stdout)
                self.assertIn(
                    f"No installed version. Target version {__version__}.",
                    preview.stdout,
                )
                self.assertEqual(list(project.iterdir()), [])

                installed = subprocess.run(
                    command,
                    cwd=project,
                    env=environment,
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(
                    installed.returncode, 0, installed.stdout + installed.stderr
                )
                with ZipFile(self.archive(harness)) as archive:
                    for name in archive.namelist():
                        if name.startswith("payload/"):
                            self.assertEqual(
                                (project / name[8:]).read_bytes(),
                                archive.read(name),
                                name,
                            )
                self.assertEqual((project / "AGENTS.md").is_file(), harness == "codex")
                zip_project = self.target / f"{harness}-zip"
                zip_project.mkdir()
                zip_install = run_python(
                    self.extract(harness) / "install.py", "--target", zip_project, "--apply"
                )
                self.assertEqual(zip_install.returncode, 0, zip_install.stderr)
                state = Path(".orquestator") / f"{harness}.json"
                cli_state = (project / state).read_bytes()
                self.assertEqual(cli_state, (zip_project / state).read_bytes())
                self.assertEqual(json.loads(cli_state)["version"], __version__)

                repeated = subprocess.run(
                    command,
                    cwd=project,
                    env=environment,
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(
                    repeated.returncode, 0, repeated.stdout + repeated.stderr
                )
                self.assertIn("0 file change(s)", repeated.stdout)

    def test_codex_preserves_project_files_and_can_upgrade(self):
        package = self.extract("codex")
        rules = b"# Project rules\r\nKeep the existing guidance.\r\n"
        plan = b"# Active plan\nExisting work.\n"
        config = b"[agents]\nmax_concurrent_threads_per_session = 3\n"
        agents_file = self.target / "AGENTS.md"
        plan_file = self.target / "PLAN.md"
        config_file = self.target / ".codex/config.toml"
        agents_file.write_bytes(rules)
        plan_file.write_bytes(plan)
        config_file.parent.mkdir()
        config_file.write_bytes(config)

        original_paths = sorted(self.target.rglob("*"))
        self.install(package)
        self.assertEqual(sorted(self.target.rglob("*")), original_paths)

        self.install(package, apply=True)
        installed_rules = agents_file.read_bytes()
        self.assertTrue(installed_rules.startswith(rules))
        self.assertIn(b"<!-- orquestator:codex:start -->\r\n", installed_rules)
        self.assertEqual(plan_file.read_bytes(), plan)
        self.assertEqual(config_file.read_bytes(), config)
        self.assertIn("0 file change(s)", self.install(package, apply=True).stdout)

        manifest = self.target / ".orquestator/codex.json"
        legacy_state = json.loads(manifest.read_bytes())
        del legacy_state["version"]
        legacy_bytes = json.dumps(legacy_state).encode()
        manifest.write_bytes(legacy_bytes)

        new_rules = (
            installed_rules + b"\r\nFollow the existing local review policy.\r\n"
        )
        agents_file.write_bytes(new_rules)
        relative_prompt = Path(".codex/orchestrator.md")
        bundled_prompt = package / "payload" / relative_prompt
        bundled_prompt.write_bytes(
            bundled_prompt.read_bytes() + b"\nUpdated packaging fixture.\n"
        )
        startup_file = package / "startup.md"
        startup_file.write_bytes(
            startup_file.read_bytes() + b"\nUpdated startup fixture.\n"
        )

        preview = self.install(package)
        self.assertIn(
            f"Installed version unrecorded. Target version {__version__}.", preview.stdout
        )
        self.assertEqual(manifest.read_bytes(), legacy_bytes)
        self.install(package, apply=True)
        self.assertEqual(json.loads(manifest.read_bytes())["version"], __version__)
        self.assertEqual(
            (self.target / relative_prompt).read_bytes(), bundled_prompt.read_bytes()
        )
        upgraded_rules = agents_file.read_bytes()
        self.assertTrue(upgraded_rules.startswith(rules))
        self.assertTrue(
            upgraded_rules.endswith(b"\r\nFollow the existing local review policy.\r\n")
        )
        self.assertIn(b"Updated startup fixture.", upgraded_rules)
        self.assertEqual(upgraded_rules.count(b"<!-- orquestator:codex:start -->"), 1)
        self.assertEqual(config_file.read_bytes(), config)
        self.assertEqual(plan_file.read_bytes(), plan)

    def test_conflict_prevents_writes(self):
        package = self.extract("codex")
        conflict = self.target / ".codex/agents/reviewer.toml"
        conflict.parent.mkdir(parents=True)
        conflict.write_bytes(b"# A local reviewer\n")
        original_paths = sorted(self.target.rglob("*"))

        result = self.install(package, apply=True, expected_exit=1)

        self.assertIn(".codex/agents/reviewer.toml", result.stdout)
        self.assertEqual(conflict.read_bytes(), b"# A local reviewer\n")
        self.assertEqual(sorted(self.target.rglob("*")), original_paths)

    def test_version_stays_unchanged_when_an_upgrade_conflicts(self):
        package = self.extract("opencode")
        metadata = package / "bundle.json"
        older_version = "0.0.1"
        metadata.write_text(
            json.dumps({"harness": "opencode", "version": older_version}),
            encoding="utf-8",
        )
        self.install(package, apply=True)
        manifest = self.target / ".orquestator/opencode.json"
        installed_state = manifest.read_bytes()
        self.assertEqual(json.loads(installed_state)["version"], older_version)
        prompt = self.target / ".opencode/agents/orchestrator.md"
        prompt.write_bytes(b"# Local orchestrator instructions\n")

        result = self.install(self.extract("opencode"), apply=True, expected_exit=1)

        self.assertIn(
            f"Installed version {older_version}. Target version {__version__}.", result.stdout
        )
        self.assertEqual(manifest.read_bytes(), installed_state)
        self.assertEqual(prompt.read_bytes(), b"# Local orchestrator instructions\n")

    def test_codex_uses_active_override(self):
        package = self.extract("codex")
        normal = self.target / "AGENTS.md"
        override = self.target / "AGENTS.override.md"
        normal.write_bytes(b"# Normal instructions\n")
        override.write_bytes(b"# Active instructions\n")

        self.install(package, apply=True)

        self.assertEqual(normal.read_bytes(), b"# Normal instructions\n")
        self.assertTrue(override.read_bytes().startswith(b"# Active instructions\n"))
        self.assertIn(b"<!-- orquestator:codex:start -->", override.read_bytes())

    def test_shared_role_has_harness_specific_skill_loading(self):
        codex = self.extract("codex") / "payload/.codex/agents/architect.toml"
        opencode = self.extract("opencode") / "payload/.opencode/agents/architect.md"
        for role in (codex, opencode):
            text = role.read_text(encoding="utf-8")
            self.assertIn("You are the ARCHITECTURE SPECIALIST", text)
            self.assertNotIn("{{role_preamble}}", text)
            self.assertNotIn("{{skill_loading}}", text)
        self.assertIn(
            "Read .agents/skills/building-panorama/SKILL.md",
            codex.read_text(encoding="utf-8"),
        )
        self.assertIn(
            "Load the building-panorama skill", opencode.read_text(encoding="utf-8")
        )

    def test_locally_edited_startup_block_is_preserved(self):
        package = self.extract("codex")
        self.install(package, apply=True)
        agents_file = self.target / "AGENTS.md"
        edited = agents_file.read_bytes().replace(
            b"## Orquestator MultiAgents", b"## Local startup policy"
        )
        agents_file.write_bytes(edited)

        result = self.install(package, apply=True, expected_exit=1)

        self.assertIn("locally edited", result.stdout)
        self.assertEqual(agents_file.read_bytes(), edited)

    def test_symlink_cannot_redirect_an_install(self):
        package = self.extract("codex")
        external = self.workspace / "outside"
        external.mkdir()
        link = self.target / ".agents"
        try:
            link.symlink_to(external, target_is_directory=True)
        except (NotImplementedError, OSError):
            self.skipTest("Directory links are unavailable")

        result = self.install(package, apply=True, expected_exit=1)

        self.assertIn("symbolic link", result.stderr)
        self.assertEqual(list(external.iterdir()), [])
        self.assertFalse((self.target / "AGENTS.md").exists())

    def test_opencode_installs_skills_and_uses_local_model_configuration(self):
        package = self.extract("opencode")
        self.install(package, apply=True)

        agent = (self.target / ".opencode/agents/orchestrator.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("mode: primary", agent)
        self.assertNotIn("<cloud-model-id>", agent)
        self.assertFalse((self.target / "AGENTS.md").exists())
        for agent_path in (self.target / ".opencode/agents").glob("*.md"):
            description = agent_path.read_text(encoding="utf-8").splitlines()[1]
            self.assertIsInstance(
                json.loads(description.removeprefix("description: ")), str
            )
        for skill in ("optimizing-plan", "saving-context-handoff"):
            self.assertTrue(
                (self.target / ".opencode/commands" / f"{skill}.md").is_file()
            )
            text = (self.target / ".agents/skills" / skill / "SKILL.md").read_text(
                encoding="utf-8"
            )
            self.assertIn("disable-model-invocation: true", text)

    def test_packaged_validator_retains_its_fixtures(self):
        for harness in HARNESSES:
            package = self.extract(harness)
            skill_root = (
                ".claude/skills" if harness == "claude-code" else ".agents/skills"
            )
            skill = package / "payload" / skill_root / "detecting-work-system/scripts"
            for name, exit_code in (
                ("plan-section0-pass.md", 0),
                ("plan-section0-no-link-fail.md", 1),
            ):
                with self.subTest(harness=harness, fixture=name):
                    result = run_python(
                        skill / "check-work-system.py", skill / "fixtures" / name
                    )
                    self.assertEqual(
                        result.returncode, exit_code, result.stdout + result.stderr
                    )

    def test_worktree_skill_is_installed_without_a_base_integrator(self):
        prompts = {
            "codex": ".codex/orchestrator.md",
            "opencode": ".opencode/agents/orchestrator.md",
            "claude-code": ".claude/agents/orchestrator.md",
        }
        for harness, prompt_path in prompts.items():
            with self.subTest(harness=harness):
                payload = self.extract(harness) / "payload"
                skill_root = (
                    ".claude/skills" if harness == "claude-code" else ".agents/skills"
                )
                skill = payload / skill_root / "isolating-parallel-work"
                self.assertTrue((skill / "SKILL.md").is_file())
                self.assertTrue((skill / "assets/integrator-template.md").is_file())
                self.assertFalse(list(payload.glob("*/agents/integrator.*")))
                self.assertIn(
                    f"{skill_root}/isolating-parallel-work/",
                    (payload / prompt_path).read_text(encoding="utf-8"),
                )
                self.assertTrue(
                    (payload / skill_root / "managing-roster/scripts/check-roster.py").is_file()
                )

    def test_claude_code_installs_native_agents_and_manual_skills(self):
        package = self.extract("claude-code")
        local_instructions = self.target / "CLAUDE.md"
        local_instructions.write_text("# Project instructions\n", encoding="utf-8")
        settings = self.target / ".claude/settings.json"
        settings.parent.mkdir()
        settings.write_text('{"agent": "local-agent"}\n', encoding="utf-8")

        self.install(package, apply=True)
        self.assertIn("0 file change(s)", self.install(package, apply=True).stdout)
        self.assertEqual(
            local_instructions.read_text(encoding="utf-8"), "# Project instructions\n"
        )
        self.assertEqual(
            settings.read_text(encoding="utf-8"), '{"agent": "local-agent"}\n'
        )
        self.assertFalse((self.target / ".agents").exists())

        agents = {
            path.stem: path.read_text(encoding="utf-8")
            for path in (settings.parent / "agents").glob("*.md")
        }
        self.assertEqual(
            set(agents),
            {
                "orchestrator",
                "architect",
                "coder",
                "reviewer",
                "technical-lead",
                "tester",
            },
        )
        for name, text in agents.items():
            with self.subTest(agent=name):
                self.assertTrue(text.startswith(f"---\nname: {name}\n"))
                self.assertIn("model: inherit", text)
                self.assertNotIn("{{", text)
        self.assertIn("subagent_type", agents["orchestrator"])
        self.assertIn("`Explore` subagents", agents["orchestrator"])
        self.assertIn(".claude/agents/", agents["orchestrator"])
        self.assertNotIn(".opencode/", agents["orchestrator"])
        self.assertIn("tools: Read, Glob, Grep, Bash, PowerShell", agents["tester"])

        skills = list((settings.parent / "skills").glob("*/SKILL.md"))
        self.assertEqual(len(skills), 14)
        for skill in skills:
            with self.subTest(skill=skill.parent.name):
                frontmatter = skill.read_text(encoding="utf-8").split("---\n", 2)[1]
                manual = skill.parent.name in (
                    "optimizing-plan",
                    "saving-context-handoff",
                )
                self.assertEqual(
                    "disable-model-invocation: true" in frontmatter, manual
                )
                description = next(
                    line
                    for line in frontmatter.splitlines()
                    if line.startswith("description: ")
                )
                self.assertIsInstance(
                    json.loads(description.removeprefix("description: ")), str
                )

    def test_plan_first_contact_requires_a_date(self):
        scripts = self.extract("codex") / "payload/.agents/skills/verify-report/scripts"
        plan = scripts / "fixtures/plan-conform-pass.md"
        result = run_python(scripts / "validate-report.py", "self-conformance", plan)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

        undated = self.workspace / "undated-plan.md"
        contents = plan.read_text(encoding="utf-8")
        undated.write_text(
            contents.replace(
                "First contact: 2026-12-08 11:15", "First contact: recorded"
            ),
            encoding="utf-8",
        )
        result = run_python(scripts / "validate-report.py", "self-conformance", undated)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("C10", result.stdout)
        self.assertIn("no date", result.stdout)


if __name__ == "__main__":
    unittest.main()
