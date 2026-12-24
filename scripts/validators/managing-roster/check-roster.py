#!/usr/bin/env python3
"""Verify a project agent file against the harness definition approved in its plan."""

import argparse
import hashlib
import json
import re
from pathlib import Path


AGENT_PATHS = {
    "claude-code": (".claude/agents", ".md"),
    "codex": (".codex/agents", ".toml"),
    "opencode": (".opencode/agents", ".md"),
}
DEFINITION_START = "\n## Approved harness definition\n\n````\n"
DEFINITION_END = "````\n"
FENCE = re.compile(r"^[ \t]*(?:(?:[-+*]|[0-9]+[.)])[ \t]+)?(`{3,}|~{3,})(.*)$")
SECTION_9 = re.compile(r"^#{1,3}\s*9[.)]?(?:[ \t]|$)")
TOP_HEADING = re.compile(r"^#{1,2}\s+|^###\s*[0-9]+[.)]?(?:[ \t]|$)")


def visible_markdown_lines(text):
    """Ignore fenced examples and HTML comments when reading the plan."""
    fence = ""
    comment = False
    for line in text.splitlines():
        if fence:
            marker = line.strip()
            if len(marker) >= len(fence) and set(marker) == {fence[0]}:
                fence = ""
            continue
        if comment:
            comment = "-->" not in line
            continue
        marker = FENCE.match(line)
        if marker and (marker[1][0] == "~" or "`" not in marker[2]):
            fence = marker[1]
            continue
        visible, opening, remainder = line.partition("<!--")
        while opening:
            _, closing, remainder = remainder.partition("-->")
            if not closing:
                comment = True
                break
            _, opening, remainder = remainder.partition("<!--")
        yield visible


def current_revision(plan, role):
    prefix = f"- Role approval ({role}):"
    entry = ""
    in_team = False
    for line in visible_markdown_lines(plan.read_text(encoding="utf-8")):
        if not in_team:
            in_team = bool(SECTION_9.match(line))
            continue
        if TOP_HEADING.match(line):
            break
        content = line.lstrip(" ")
        if len(line) - len(content) <= 3 and content.startswith(prefix):
            entry = content.removeprefix(prefix).strip()
    if entry in ("", "pending", "retired"):
        raise ValueError(f"No current approved revision for {role}.")
    link = re.fullmatch(
        rf"\[revision ([1-9][0-9]*)\]\(roster-approval-{role}-v\1\.md\)",
        entry,
    )
    if link is None:
        raise ValueError(f"Invalid current approval link for {role}.")
    return link.group(1)


def verify(plan, harness, role):
    revision = current_revision(plan, role)
    approval = plan.with_name(f"roster-approval-{role}-v{revision}.md")
    metadata, delimiter, definition = approval.read_text(encoding="utf-8").partition(
        DEFINITION_START
    )
    metadata = "\n".join(visible_markdown_lines(metadata))
    header = f"# {role} approval, revision {revision}"
    if not metadata.startswith(f"{header}\n"):
        raise ValueError(f"{approval.name} must identify {role} revision {revision}.")
    if f"- Harness: {harness}" not in metadata.splitlines():
        raise ValueError(f"{approval.name} must identify the {harness} harness.")
    if not re.search(
        r"^- User approval: [0-9]{4}-[0-9]{2}-[0-9]{2} — \S", metadata, re.M
    ):
        raise ValueError(f"{approval.name} needs a dated user approval reference.")
    snapshot = definition.removesuffix(DEFINITION_END)
    if (
        not delimiter
        or not definition.endswith(f"\n{DEFINITION_END}")
        or not snapshot.strip()
    ):
        raise ValueError(f"{approval.name} needs the complete fenced harness definition.")
    directory, extension = AGENT_PATHS[harness]
    active = plan.parent / directory / f"{role}{extension}"
    if active.read_text(encoding="utf-8") != snapshot:
        raise ValueError(f"{active} differs from approved revision {revision}.")
    subject = json.dumps([harness, role, revision, snapshot], ensure_ascii=False)
    return revision, hashlib.sha256(subject.encode("utf-8")).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("harness", choices=AGENT_PATHS)
    parser.add_argument("role")
    approval = parser.add_mutually_exclusive_group()
    approval.add_argument("--subject", action="store_true", help="print the approval subject digest")
    approval.add_argument("--approved-digest", help="compare with an independently approved subject")
    args = parser.parse_args()
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", args.role):
        parser.error("role must be a lowercase kebab-case name")
    try:
        revision, subject = verify(args.plan, args.harness, args.role)
        if args.approved_digest is not None and args.approved_digest != subject:
            raise ValueError("Independent approval does not match the current role revision.")
    except (OSError, ValueError) as error:
        parser.exit(1, f"FAIL: {error}\n")
    if args.subject:
        print(subject)
    elif args.approved_digest is not None:
        print(f"OK: {args.role} matches the supplied approval subject for {args.harness} revision {revision}.")
    else:
        print(f"OK: {args.role} matches approved {args.harness} revision {revision}.")


if __name__ == "__main__":
    main()
