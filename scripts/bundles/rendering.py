"""Render the shared definitions and harness adapter into project files."""

import json
import re
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[1]
# Wheels place the definitions beside the Python modules.
SOURCE = PACKAGE if (PACKAGE / "core").is_dir() else PACKAGE.parent / "src"
ADAPTERS = {
    "codex": {
        "install_roots": {"harness": ".codex/", "skills": ".agents/skills/"},
        "project_skill_examples": ".codex/agents/, .agents/skills/",
        "start": "Open a new Codex session in the target project and trust the project when prompted.",
    },
    "opencode": {
        "install_roots": {"harness": ".opencode/", "templates": "templates/"},
        "project_skill_examples": ".opencode/skills/, .agents/skills/, /opsx:* commands",
        "harness_name": "OpenCode",
        "tier_one_mode": " (use OpenCode's built-in `plan` agent)",
        "disable_model_invocation": True,
        "start": "Open OpenCode in the target project and select the `orchestrator` primary agent.",
    },
    "claude-code": {
        "install_roots": {"harness": ".claude/"},
        "project_skill_examples": ".claude/skills/, .claude/commands/",
        "skill_directory": ".claude/skills/",
        "harness_name": "Claude Code",
        "explorer_role": "Explore",
        "disable_model_invocation": True,
        "start": "Run `claude --agent orchestrator` from the project root.",
    },
}
USER_SKILLS = ("optimizing-plan", "saving-context-handoff")
TOKEN = re.compile(rb"\{\{([a-z_]+)\}\}")


def read_source(path):
    """Normalize packaged text even when the sources came from outside Git."""
    content = path.read_bytes()
    if path.name == "LICENSE" or path.suffix in {".md", ".py", ".toml", ".txt", ".yaml"}:
        return content.replace(b"\r\n", b"\n")
    return content


def source_files(directory):
    if not directory.is_dir():
        raise ValueError(f"Missing package source directory: {directory}")
    for path in sorted(directory.rglob("*")):
        relative = path.relative_to(directory)
        if {"__pycache__", ".DS_Store"}.intersection(relative.parts):
            continue
        if path.is_symlink():
            raise ValueError(f"Source file must not be a symbolic link: {path}")
        if path.is_file() and path.suffix != ".pyc":
            yield relative.as_posix(), read_source(path)


def render(content, values):
    def substitute(match):
        key = match[1].decode("ascii")
        if key not in values:
            raise ValueError(f"Unknown build token: {key}")
        return values[key].encode("utf-8")

    return TOKEN.sub(substitute, content)


def role_values(adapter, role):
    source = SOURCE / "core/roles" / f"{role}.md"
    if not source.is_file():
        return {}

    description, body = read_source(source).split(b"\n\n", 1)
    fragments = adapter / "roles" / role
    preamble = fragments / "preamble.md"
    values = {"role_preamble": ""}
    if preamble.is_file():
        values["role_preamble"] = (
            preamble.read_text(encoding="utf-8").rstrip("\n") + "\n\n"
        )
    loading = fragments / "skill-loading.md"
    if loading.is_file():
        values["skill_loading"] = loading.read_text(encoding="utf-8")

    instructions = render(body, values).decode("utf-8")
    toml_body = (
        f"'''{instructions}'''"
        if "'''" not in instructions
        else json.dumps(instructions, ensure_ascii=False)
    )
    return {
        "role_description": json.dumps(description.decode("utf-8"), ensure_ascii=False),
        "role_body": instructions,
        "toml_role_body": toml_body,
    }


def render_installation(harness):
    adapter_path = SOURCE / "adapters" / harness
    adapter = ADAPTERS[harness]
    agent_directory = adapter["install_roots"]["harness"] + "agents/"
    skill_directory = adapter.get("skill_directory", ".agents/skills/")
    values = {
        "agent_directory": agent_directory,
        "project_skill_examples": adapter["project_skill_examples"],
    }
    orchestrator = adapter_path / "orchestrator"
    if orchestrator.is_dir():
        prompt_values = {
            **values,
            "harness_name": adapter["harness_name"],
            "skill_directory": skill_directory,
            "explorer_role": adapter.get("explorer_role", "explore"),
            "tier_one_mode": adapter.get("tier_one_mode", ""),
            "tool_scope": (orchestrator / "tool-scope.md").read_text(encoding="utf-8")
            + "\n",
            "user_skills": (orchestrator / "user-skills.md").read_text(
                encoding="utf-8"
            ),
        }
        prompt = read_source(SOURCE / "core/orchestrator.md")
        values["orchestrator_body"] = (
            render(prompt, prompt_values).decode("utf-8").removesuffix("\n")
        )

    sources = [
        (skill_directory, SOURCE / "core/skills"),
        ("templates/", SOURCE / "core/templates"),
    ]
    sources.extend(
        (prefix, adapter_path / "files" / name)
        for name, prefix in adapter["install_roots"].items()
    )

    payload = {}
    for namespace, directory in sources:
        for name, content in source_files(directory):
            key = namespace + name
            if key in payload:
                raise ValueError(f"{harness} adapter duplicates a shared file: {key}")
            path = Path(key)
            if path.parent.as_posix() == agent_directory.rstrip("/"):
                content = render(
                    content, {**values, **role_values(adapter_path, path.stem)}
                )
            elif namespace == "templates/":
                content = render(content, values)
            payload[key] = content

    for name, content in source_files(PACKAGE / "validators"):
        skill, filename = name.split("/", 1)
        key = f"{skill_directory}{skill}/scripts/{filename}"
        if key in payload:
            raise ValueError(f"{harness} validator duplicates a skill file: {key}")
        payload[key] = content

    if adapter.get("disable_model_invocation"):
        for skill in USER_SKILLS:
            path = f"{skill_directory}{skill}/SKILL.md"
            content = payload[path]
            if not content.startswith(b"---\n"):
                raise ValueError(f"Expected skill frontmatter: {path}")
            payload[path] = b"---\ndisable-model-invocation: true\n" + content[4:]

    startup = adapter_path / "startup.md"
    return payload, read_source(startup) if startup.is_file() else None
