#!/usr/bin/env python3
"""Run a packaged validator through a typed, project-scoped command line."""

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path


def existing_path(root, value):
    candidate = Path(value)
    if candidate.is_absolute() or candidate.drive or ".." in candidate.parts:
        raise argparse.ArgumentTypeError("use a path relative to the project")
    try:
        resolved = (root / candidate).resolve(strict=True)
    except (OSError, RuntimeError):
        raise argparse.ArgumentTypeError("path does not resolve") from None
    if not resolved.is_relative_to(root) or not resolved.is_file():
        raise argparse.ArgumentTypeError("expected a file inside the project")
    relative = str(resolved.relative_to(root))
    return f"./{relative}" if relative.startswith("-") else relative


def role(value):
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", value):
        raise argparse.ArgumentTypeError("expected a lowercase kebab-case role")
    return value


def roles(value):
    return ",".join(role(name) for name in value.split(","))


def digest(value):
    if not re.fullmatch(r"[0-9a-f]{64}", value):
        raise argparse.ArgumentTypeError("expected a lowercase SHA-256 digest")
    return value


def revision(value):
    if not re.fullmatch(r"(?:(?:[0-9a-f]{40}|[0-9a-f]{64})(?:\+[0-9a-f]{64})?|artifact:[0-9a-f]{64})", value):
        raise argparse.ArgumentTypeError("expected a commit identity or an artifact SHA-256")
    return value


def pattern(value):
    if not value or len(value) > 512:
        raise argparse.ArgumentTypeError("pattern must contain 1 to 512 characters")
    return value


def make_parser(root):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--project", type=Path, required=True, help="approved project root")
    commands = parser.add_subparsers(dest="validator", required=True)

    def artifact(value):
        return existing_path(root, value)

    def command(name, skill, script, prefix=()):
        target = commands.add_parser(name, allow_abbrev=False)
        target.set_defaults(packaged=(skill, script), prefix=prefix)
        return target

    simple = (
        ("brief", "briefing", "validate-brief.py", ()),
        ("fixed-brief", "briefing", "validate-brief.py", ("--fixed",)),
        ("panorama", "building-panorama", "check-panorama.py", ()),
        ("fixtures", "authoring-fixtures", "check-manifest.py", ()),
        ("work-system", "detecting-work-system", "check-work-system.py", ()),
        ("evaluation", "evaluate-team", "validate-evaluation.py", ()),
        ("language-guide", "following-language-guide", "check-language-guide.py", ()),
        ("citations", "verify-report", "validate-report.py", ("citations",)),
        ("self-conformance", "verify-report", "validate-report.py", ("self-conformance",)),
    )
    for name, skill, script, prefix in simple:
        command(name, skill, script, prefix).add_argument("artifact", type=artifact)

    workflow = command("workflow", "designing-workflow", "check-workflow.py")
    workflow.add_argument("artifact", type=artifact)
    workflow.add_argument("--roles", type=roles, required=True)

    evaluation = command("escalation", "escalating-fronts", "check-escalation.py")
    evaluation.add_argument("artifact", type=artifact)
    evaluation.add_argument("--pack", type=artifact)

    check = command("review", "reviewing-code", "check-review.py")
    check.add_argument("artifact", type=artifact)
    check.add_argument("--revision", type=revision, required=True)

    handoff = command("handoff", "saving-context-handoff", "check-handoff.py")
    handoff.add_argument("artifact", type=artifact)
    handoff.add_argument("--plan", type=artifact)

    archive = command("archive", "optimizing-plan", "check-plan-archive.py")
    archive.add_argument("artifact", type=artifact)
    archive.add_argument("--archive", type=artifact)
    archive.add_argument("--plan", type=artifact)

    roster = command("roster", "managing-roster", "check-roster.py")
    roster.add_argument("artifact", type=artifact)
    roster.add_argument("harness", choices=("codex", "opencode", "claude-code"))
    roster.add_argument("role", type=role)
    evidence = roster.add_mutually_exclusive_group()
    evidence.add_argument("--subject", action="store_true")
    evidence.add_argument("--approved-digest", type=digest)

    guard = command("plan-guard", "verify-report", "validate-report.py", ("plan-guard",))
    guard.add_argument("--before", type=artifact, required=True)
    guard.add_argument("--after", type=artifact, required=True)
    guard.add_argument("--archive-manifest", type=artifact)

    recount = command("recount", "verify-report", "validate-report.py", ("recount",))
    recount.add_argument("--artifact", dest="recount_artifact", type=artifact, required=True)
    recount.add_argument("--pattern", type=pattern, required=True)
    recount.add_argument("--reported", type=int, required=True)
    recount.add_argument("--checked-pattern", type=pattern)
    return parser


def validator_path(skill, script):
    parent = Path(__file__).resolve().parent
    if parent.name == "scripts":
        base = parent.parents[1]
        candidate = base / skill / "scripts" / script
    else:
        base = parent.parent
        candidate = base / skill / script
    resolved = candidate.resolve(strict=True)
    if not resolved.is_relative_to(base) or resolved != candidate:
        raise ValueError("validator is outside its packaged location")
    return resolved


def validator_args(args):
    result = list(args.prefix)
    if hasattr(args, "artifact"):
        result.append(args.artifact)
    if args.validator == "roster":
        result.extend((args.harness, args.role))
    if args.validator == "review":
        result.extend(("--root", ".", "--revision", args.revision))
    if getattr(args, "subject", False):
        result.append("--subject")

    named = (
        ("roles", "roles"), ("pack", "pack"), ("plan", "plan"),
        ("archive", "archive"), ("approved_digest", "approved-digest"),
        ("before", "before"), ("after", "after"),
        ("archive_manifest", "archive-manifest"),
        ("recount_artifact", "artifact"), ("pattern", "pattern"),
        ("reported", "reported"), ("checked_pattern", "checked-pattern"),
    )
    for field, flag in named:
        value = getattr(args, field, None)
        if value is not None:
            if flag in ("roles", "pack"):
                result.extend((f"--{flag}", str(value)))
            else:
                result.append(f"--{flag}={value}")
    return result


def main():
    root = Path.cwd().resolve()
    args = make_parser(root).parse_args()
    try:
        if not args.project.is_absolute() or args.project.resolve(strict=True) != root:
            print("FAIL: launch directory does not match the approved project root.", file=sys.stderr)
            return 1
        script = validator_path(*args.packaged)
        environment = {key: os.environ[key] for key in ("SYSTEMROOT",) if key in os.environ}
        result = subprocess.run(
            [sys.executable, "-I", "-S", "-B", str(script), *validator_args(args)],
            cwd=root,
            stdin=subprocess.DEVNULL,
            env=environment,
            check=False,
            timeout=60,
        )
    except (OSError, ValueError, subprocess.TimeoutExpired):
        print("FAIL: packaged validator unavailable or timed out.", file=sys.stderr)
        return 1
    return result.returncode


if __name__ == "__main__":
    sys.exit(main())
