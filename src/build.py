"""Generate installable ZIPs from the common source and each harness adapter."""

import argparse
import json
import re
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

SOURCE = Path(__file__).resolve().parent
ADAPTERS = {
    "codex": {
        "install_roots": {"harness": ".codex/", "skills": ".agents/skills/"},
        "project_skill_examples": ".codex/agents/, .agents/skills/",
        "start": "Open a new Codex session in the target project and trust the project when prompted.",
    },
    "opencode": {
        "install_roots": {"harness": ".opencode/", "templates": "templates/"},
        "project_skill_examples": ".opencode/skills/, .agents/skills/, /opsx:* commands",
        "start": "Open OpenCode in the target project and select the `orchestrator` primary agent.",
    },
}
USER_SKILLS = ("optimizing-plan", "saving-context-handoff")
TOKEN = re.compile(rb"\{\{([a-z_]+)\}\}")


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
            yield relative.as_posix(), path.read_bytes()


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

    description, body = source.read_bytes().split(b"\n\n", 1)
    fragments = adapter / "roles" / role
    preamble = fragments / "preamble.md"
    values = {"role_preamble": ""}
    if preamble.is_file():
        values["role_preamble"] = preamble.read_text(encoding="utf-8").rstrip("\n") + "\n\n"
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
    values = {
        "agent_directory": f".{harness}/agents/",
        "project_skill_examples": adapter["project_skill_examples"],
    }
    sources = [
        (".agents/skills/", SOURCE / "core/skills"),
        ("templates/", SOURCE / "core/templates"),
    ]
    sources.extend((prefix, adapter_path / "files" / name) for name, prefix in adapter["install_roots"].items())

    payload = {}
    for namespace, directory in sources:
        for name, content in source_files(directory):
            key = namespace + name
            if key in payload:
                raise ValueError(f"{harness} adapter duplicates a shared file: {key}")
            path = Path(key)
            if path.parent.as_posix() == f".{harness}/agents":
                content = render(content, {**values, **role_values(adapter_path, path.stem)})
            elif namespace == "templates/":
                content = render(content, values)
            payload[key] = content

    if harness == "opencode":
        for skill in USER_SKILLS:
            path = f".agents/skills/{skill}/SKILL.md"
            content = payload[path]
            if not content.startswith(b"---\n"):
                raise ValueError(f"Expected skill frontmatter: {path}")
            payload[path] = b"---\ndisable-model-invocation: true\n" + content[4:]

    startup = adapter_path / "startup.md"
    return payload, startup.read_bytes() if startup.is_file() else None


def package_files(harness):
    payload, startup = render_installation(harness)
    files = {f"payload/{name}": content for name, content in payload.items()}
    if startup is not None:
        files["startup.md"] = startup

    files["LICENSE"] = (SOURCE.parent / "LICENSE").read_bytes()
    files["install.py"] = (SOURCE / "install.py").read_bytes()
    files["bundle.json"] = (json.dumps({"harness": harness}) + "\n").encode()
    files["README.md"] = f"""# Orquestator MultiAgents for {harness}

Extract the ZIP, then preview and apply the installation from the extracted directory.

```sh
python3 install.py --target /path/to/project
python3 install.py --target /path/to/project --apply
```

{ADAPTERS[harness]["start"]}

For an upgrade, use the same commands from the new ZIP. The installer reports
local edits and conflicts before writing. Review the resulting project diff
before committing any installed files. Project plans and handoffs stay in the
target project. Validators use the Python standard library.
""".encode("utf-8")
    return files


def write_package(destination, files):
    with NamedTemporaryFile(dir=destination.parent, delete=False) as temporary:
        temp_path = Path(temporary.name)
    try:
        with ZipFile(temp_path, "w") as archive:
            for name, data in sorted(files.items()):
                member = ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
                member.create_system = 3
                member.external_attr = 0o100644 << 16
                archive.writestr(member, data, compress_type=ZIP_DEFLATED, compresslevel=9)
        temp_path.chmod(0o644)
        temp_path.replace(destination)
    finally:
        temp_path.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--harness", choices=ADAPTERS, help="Build only the selected harness.")
    parser.add_argument("--out", type=Path, default=SOURCE.parent / "dist")
    args = parser.parse_args()

    try:
        args.out.mkdir(parents=True, exist_ok=True)
        harnesses = (args.harness,) if args.harness else ADAPTERS
        for harness in harnesses:
            destination = args.out / f"orquestator-{harness}.zip"
            write_package(destination, package_files(harness))
            print(destination)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Build failed: {error}\n")


if __name__ == "__main__":
    main()
