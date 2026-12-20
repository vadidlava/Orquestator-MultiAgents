"""Preview or install an extracted Orquestator MultiAgents package."""

import argparse
import hashlib
import json
import os
import re
import stat
from contextlib import contextmanager, nullcontext
from pathlib import Path
from tempfile import mkstemp

PACKAGE = Path(__file__).resolve().parent
STATE_DIR = ".orquestator"
START = b"<!-- orquestator:codex:start -->"
END = b"<!-- orquestator:codex:end -->"
OPTIONAL_CONFIG = ".codex/config.toml"


def project_path(project, name):
    relative = Path(name)
    if relative.is_absolute() or ".." in relative.parts or not relative.parts:
        raise ValueError(f"Invalid project path: {name}")
    path = project
    for part in relative.parts:
        if path.exists() and not path.is_dir():
            raise ValueError(f"Expected a directory: {path}")
        path = path / part
        if path.is_symlink():
            raise ValueError(f"Resolve the project conflict at symbolic link: {path}")
    return path


def read_target(project, name):
    path = project_path(project, name)
    if path.exists() and not path.is_file():
        raise ValueError(f"Expected a file: {path}")
    return path.read_bytes() if path.is_file() else None


def digest(content):
    return hashlib.sha256(content).hexdigest()


def startup_content(name, current, startup, previous):
    newline = b"\r\n" if b"\r\n" in current else b"\n"
    body = newline.join(startup.splitlines())
    block = newline.join((START, body, END)) + newline
    begin = list(
        re.finditer(rb"^" + re.escape(START) + rb"\r?$", current, re.MULTILINE)
    )
    end = list(
        re.finditer(rb"^" + re.escape(END) + rb"(?:\r?\n|\Z)", current, re.MULTILINE)
    )

    if len(begin) == len(end) == 1 and begin[0].end() < end[0].start():
        start_index, end_index = begin[0].start(), end[0].end()
        installed = current[start_index:end_index]
        if installed != block and digest(installed) != previous:
            raise ValueError(
                f"{name} contains a locally edited or unmanaged startup block"
            )
        combined = current[:start_index] + block + current[end_index:]
    elif START in current or END in current:
        raise ValueError(f"{name} contains incomplete or duplicate startup markers")
    elif b".codex/orchestrator.md" in current:
        raise ValueError(
            f"{name} already references .codex/orchestrator.md outside the managed block"
        )
    elif current:
        separator = newline if current.endswith(newline) else newline * 2
        combined = current + separator + block
    else:
        combined = block
    return combined, digest(block)


def plan_install(project, harness, payload, startup, version):
    state_name = f"{STATE_DIR}/{harness}.json"
    existing_state = read_target(project, state_name)
    if existing_state is None:
        previous, installed_version = {}, None
    else:
        record = json.loads(existing_state)
        previous = record["files"]
        installed_version = record.get("version", "unrecorded")
    if not isinstance(previous, dict):
        raise ValueError(f"Invalid installation record: {state_name}")
    tracked = previous.copy()
    writes = {}
    conflicts = []
    notices = []
    desired = set(payload)
    for name, content in sorted(payload.items()):
        current = read_target(project, name)
        if (
            current is None
            or current == content
            or digest(current) == previous.get(name)
        ):
            tracked[name] = digest(content)
            if current != content:
                writes[name] = (current, content)
        elif name == OPTIONAL_CONFIG:
            notices.append(f"Keep existing project configuration: {name}")
            tracked.pop(name, None)
        else:
            conflicts.append(
                f"{name}: differs from both the package and the last installed copy"
            )

    if startup is not None:
        override = "AGENTS.override.md"
        name = override if read_target(project, override) else "AGENTS.md"
        desired.add(name)
        current = read_target(project, name)
        try:
            combined, tracked[name] = startup_content(
                name, current or b"", startup, previous.get(name)
            )
        except ValueError as error:
            conflicts.append(str(error))
        else:
            if combined != current:
                writes[name] = (current, combined)
            if len(combined) > 32768:
                notices.append(
                    f"{name} exceeds Codex's default 32 KiB project instruction budget."
                )

    for name in sorted(previous.keys() - desired):
        if read_target(project, name) is not None:
            notices.append(f"Review file retired from this package: {name}")
            continue
        del tracked[name]

    record = {"files": tracked, "version": version}
    state = (json.dumps(record, indent=2, sort_keys=True) + "\n").encode()
    if state != existing_state:
        writes[state_name] = (existing_state, state)
    return writes, notices, conflicts, installed_version


@contextmanager
def project_lock(project):
    lock = project_path(project, ".orquestator-install.lock")
    try:
        lock.mkdir()
    except FileExistsError as error:
        raise ValueError(
            f"Another installation holds {lock}; check for an interrupted installation"
        ) from error
    try:
        yield
    finally:
        lock.rmdir()


def apply_writes(project, writes):
    for name, (before, content) in writes.items():
        if read_target(project, name) != before:
            raise ValueError(
                f"{name} changed during installation. Re-run the installer to reconcile it."
            )
        path = project_path(project, name)
        path.parent.mkdir(parents=True, exist_ok=True)
        mode = stat.S_IMODE(path.stat().st_mode) if before is not None else 0o644
        descriptor, temp_name = mkstemp(dir=path.parent)
        temp_path = Path(temp_name)
        try:
            with os.fdopen(descriptor, "wb") as temporary:
                temporary.write(content)
            temp_path.chmod(mode)
            temp_path.replace(path)
        finally:
            temp_path.unlink(missing_ok=True)


def install_project(target, harness, payload, startup, *, version, apply):
    project = target.resolve(strict=True)
    if not project.is_dir():
        raise ValueError(f"Target must be a directory: {project}")
    if not payload:
        raise ValueError(
            "Missing package payload. Extract the entire ZIP before running its installer."
        )

    with project_lock(project) if apply else nullcontext():
        writes, notices, conflicts, installed_version = plan_install(
            project, harness, payload, startup, version
        )
        installed = (
            "No installed version" if installed_version is None
            else f"Installed version {installed_version}"
        )
        print(f"{installed}. Target version {version}.")
        for notice in notices:
            print(notice)
        for conflict in conflicts:
            print(f"Conflict: {conflict}")
        if conflicts:
            raise ValueError("Resolve the conflicts and run the installer again")

        for name, (before, _) in writes.items():
            print(f"{'Create' if before is None else 'Update'} {name}")
        if apply:
            apply_writes(project, writes)
        action = "applied" if apply else "planned"
        print(f"{harness}: {len(writes)} file change(s) {action} in {project}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--target", required=True, type=Path, help="Existing project directory."
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Write the installation. The default is a preview.",
    )
    args = parser.parse_args()

    try:
        metadata = json.loads((PACKAGE / "bundle.json").read_bytes())
        harness = metadata["harness"]
        version = metadata["version"]
        if harness not in ("codex", "opencode", "claude-code"):
            raise ValueError(f"Unknown harness: {harness}")
        payload_root = PACKAGE / "payload"
        payload = {
            path.relative_to(payload_root).as_posix(): path.read_bytes()
            for path in payload_root.rglob("*")
            if path.is_file()
        }
        startup_path = PACKAGE / "startup.md"
        startup = startup_path.read_bytes() if startup_path.is_file() else None
        install_project(
            args.target, harness, payload, startup, version=version, apply=args.apply
        )
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f"Installation stopped: {error}\n")


if __name__ == "__main__":
    main()
