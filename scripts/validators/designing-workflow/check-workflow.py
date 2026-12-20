#!/usr/bin/env python3
"""Validate the mechanical structure of a workflow definition.

Usage:
    python3 check-workflow.py <workflow-file> --roles <comma-separated roster roles>

Checks:
  (a) Every stage has an owner, an input and an artefact (non-empty,
      not a placeholder). Stage numbers run 1..N in order.
  (b) Every stage's owner is a role on the roster (--roles).
  (c) A Gates section exists and every gate names who approves it
      (the user, or a role on the roster).

This is the mechanical half of validating a workflow before it rules;
the content validation is the architecture specialist's judgement and
the final approval is the user's. The PLAN.md section 0 record (work
system, workflow state per work type, governing workflow) is checked
by the detecting-work-system skill's check-work-system.py.

Exit 0 prints "OK: ...".
Any failure exits 1 and lists each failure.
Only the Python standard library is used; runs on macOS, Linux, Windows.
"""

import re
import sys
from pathlib import Path

HEADING_RE = re.compile(r"^#{1,4}\s+(.*)$")
PLACEHOLDER_RE = re.compile(r"<[^>]*>")


def section_lines(lines, start_pred):
    """Lines of the section whose heading satisfies start_pred.

    The section ends at the next heading of equal or higher level.
    Returns None when no such heading exists.
    """
    start = None
    start_level = None
    for i, line in enumerate(lines):
        m = HEADING_RE.match(line)
        if m and start_pred(m.group(1).strip()):
            start = i
            start_level = len(line) - len(line.lstrip("#"))
            break
    if start is None:
        return None
    block = []
    for line in lines[start + 1:]:
        m = HEADING_RE.match(line)
        if m and len(line) - len(line.lstrip("#")) <= start_level:
            break
        block.append(line)
    return block



def parse_stages(lines):
    """Yield (number, stage, owner, input, artefact) per table row."""
    rows = []
    for line in lines:
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 5:
            continue
        if not cells[0].isdigit():
            continue
        rows.append(tuple(cells[:5]))
    return rows


def normalise_role(name):
    """Role name without parentheticals, lower-cased."""
    return re.sub(r"\s*\([^)]*\)", "", name).strip().lower()


def check_workflow(path, roles):
    failures = []
    text = path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    roster = {normalise_role(r) for r in roles if r.strip()}

    # (a) Stages: owner/input/artefact present, numbers 1..N in order.
    rows = parse_stages(lines)
    if not rows:
        return ["FAIL: no stages table found in the workflow file"]
    numbers = [int(r[0]) for r in rows]
    if numbers != list(range(1, len(rows) + 1)):
        failures.append(
            f"FAIL: stage numbers are not 1..{len(rows)} in order: {numbers}"
        )
    for number, stage, owner, input_text, artefact in rows:
        for label, value in (
            ("owner", owner),
            ("input", input_text),
            ("artefact", artefact),
        ):
            if not value or PLACEHOLDER_RE.search(value):
                failures.append(
                    f"FAIL: stage {number} ({stage}) has no {label}"
                )
        # (b) Owner is a role on the roster.
        if owner and not PLACEHOLDER_RE.search(owner):
            if normalise_role(owner) not in roster:
                failures.append(
                    f"FAIL: stage {number} ({stage}) names owner "
                    f"'{owner}', which is not on the roster"
                )

    # (c) Gates: section exists, every gate names its approver.
    gates = section_lines(
        lines, lambda t: t.lower().startswith("gates")
    )
    if gates is None:
        failures.append("FAIL: no Gates section in the workflow file")
    else:
        bullets = [l for l in gates if l.strip().startswith("- ")]
        if not bullets:
            failures.append("FAIL: Gates section has no gates")
        for bullet in bullets:
            lowered = bullet.lower()
            names_approver = "user" in lowered or any(
                role and role in lowered for role in roster
            )
            if not names_approver:
                failures.append(
                    "FAIL: gate names no approver (user or a roster role): "
                    f"{bullet.strip()}"
                )

    if failures:
        return failures
    return [
        f"OK: {len(rows)} stages validated, gates name their approvers"
    ]



def main(argv):
    positional = []
    roles = []
    i = 1
    while i < len(argv):
        if argv[i] == "--roles":
            if i + 1 >= len(argv):
                print("usage: check-workflow.py <workflow-file> "
                      "--roles <csv>")
                return 2
            roles = [r.strip() for r in argv[i + 1].split(",")]
            i += 2
        else:
            positional.append(argv[i])
            i += 1

    if len(positional) != 1:
        print("usage: check-workflow.py <workflow-file> --roles <csv>")
        return 2
    workflow = Path(positional[0])
    if not workflow.is_file():
        print(f"FAIL: workflow file not found: {workflow}")
        return 1
    if not roles:
        print("FAIL: --roles is required")
        return 2
    result = check_workflow(workflow, roles)

    if result and result[0].startswith("OK"):
        print(result[0])
        return 0
    print("\n".join(result))
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
