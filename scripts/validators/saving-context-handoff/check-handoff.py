#!/usr/bin/env python3
"""Validate a HANDOFF.md against the handoff template and PLAN.md §10.

Usage:
    python3 check-handoff.py <handoff-file> [--plan <plan-file>]

The handoff format is defined in assets/handoff-template.md. Checks:
  (a) Header fields present and well-formed: `Date:` (YYYY-MM-DD),
      `Plan:` pointing at PLAN.md, `Task state:` one of pending /
      in progress / blocked / done, `Next step:` non-empty.
  (b) Every required section exists — Original request (verbatim),
      Current state (§0/§10), Decisions and why, Roster and current
      evaluation (§9), Green light and scope, Blockers and open
      questions, Files touched and evidence, What not to do on resume —
      and carries real content: at least one content line that is not a
      template placeholder. An explicit "none — <reason>" is content.
  (c) Pointers, not only prose: Current state names the active task and
      the workflow; Decisions carries at least one pointer (§, a path,
      or file:line); Roster points at the §9 evaluation; Green light
      states its scope.
  (d) With --plan, the handoff's task state and next step match the
      latest `Task state:` line in PLAN.md §10 (the last one is the
      current one; §10 governs on any contradiction).

Prints the handoff's sha256 (over the file bytes) for the §10 entry
that records the save.

Exit 0 prints what was verified. Any failure exits 1 and lists each
failure. Only the Python standard library is used; runs on macOS,
Linux, Windows.
"""

import argparse
import hashlib
import re
import sys
from pathlib import Path

HEADER_RE = {
    "date": re.compile(r"^-\s*Date:\s*(\d{4}-\d{2}-\d{2})\b", re.IGNORECASE),
    "plan": re.compile(r"^-\s*Plan:\s*(.+)$", re.IGNORECASE),
    "task_state": re.compile(r"^-\s*Task state:\s*(.+?)\s*$", re.IGNORECASE),
    "next_step": re.compile(r"^-\s*Next step:\s*(.+?)\s*$", re.IGNORECASE),
}
TASK_STATES = {"pending", "in progress", "blocked", "done"}
HEADING_RE = re.compile(r"^##\s+(.+?)\s*$")
PLACEHOLDER_RE = re.compile(r"<[^>]+>")
POINTER_RE = re.compile(
    r"§\d+|[\w.-]+/[\w./-]+|\b[\w.-]+\.[A-Za-z]{1,10}:\d+\b|PLAN\.md"
)

# Required sections: (label, heading pattern, required content patterns).
REQUIRED_SECTIONS = [
    ("Original request (verbatim)",
     re.compile(r"original request", re.IGNORECASE), []),
    ("Current state (§0/§10)",
     re.compile(r"current state", re.IGNORECASE),
     [("the active task", re.compile(r"active task", re.IGNORECASE)),
      ("the workflow state", re.compile(r"workflow", re.IGNORECASE))]),
    ("Decisions and why",
     re.compile(r"decisions", re.IGNORECASE),
     [("at least one pointer (§, path, or file:line)", POINTER_RE)]),
    ("Roster and current evaluation (§9)",
     re.compile(r"roster", re.IGNORECASE),
     [("the §9 evaluation", re.compile(r"§9|evaluation", re.IGNORECASE))]),
    ("Green light and scope",
     re.compile(r"green light", re.IGNORECASE),
     [("its scope", re.compile(r"scope", re.IGNORECASE))]),
    ("Blockers and open questions",
     re.compile(r"blockers", re.IGNORECASE), []),
    ("Files touched and evidence",
     re.compile(r"files touched", re.IGNORECASE), []),
    ("What not to do on resume",
     re.compile(r"what not to do", re.IGNORECASE), []),
]

SECTION_10_RE = re.compile(r"^##\s+10\.")
ANY_SECTION_RE = re.compile(r"^##\s+\d+\.")
PLAN_TASK_STATE_RE = re.compile(
    r"task state:\s*(.+?)(?:\s*[—–·;]|$)", re.IGNORECASE
)
PLAN_NEXT_STEP_RE = re.compile(r"next step:\s*(.+?)\s*$", re.IGNORECASE)


def parse_sections(lines):
    """Split into (heading, body lines) per `## ` heading."""
    sections = []
    current = None
    for line in lines:
        match = HEADING_RE.match(line)
        if match:
            current = (match.group(1), [])
            sections.append(current)
        elif current is not None:
            current[1].append(line)
    return sections


def content_lines(body):
    """Body lines carrying real content, not template placeholders.

    HTML comments and <...> placeholder spans (which may cross lines)
    are stripped first. A remaining line counts only if, past its list
    marker and any short "Label:" prefix, it still carries at least
    three words — so a template line reduced to its labels ("- Scope:
    — not covered:") is not content, while "none — no blockers" is.
    """
    text = "\n".join(body)
    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)
    text = re.sub(r"<[^>]+>", "", text, flags=re.DOTALL)
    real = []
    for line in text.splitlines():
        stripped = re.sub(r"^[-*\d.\s]+", "", line.strip())
        if not stripped:
            continue
        residue = stripped
        label = re.match(r"^([^:]{1,40}):\s*(.*)$", stripped)
        if label and len(label.group(1).split()) <= 4:
            residue = label.group(2)
        if len(re.findall(r"[A-Za-zÀ-ÿ]{2,}", residue)) >= 3:
            real.append(line)
    return real


def normalize(text):
    return " ".join(text.split()).strip().rstrip(".").lower()


def plan_section_10_state(plan_lines):
    """(task state, next step) from §10's latest Task state line."""
    in_section = False
    state_lines = []
    for line in plan_lines:
        if SECTION_10_RE.match(line):
            in_section = True
            continue
        if in_section and ANY_SECTION_RE.match(line):
            break
        if in_section and "task state:" in line.lower():
            state_lines.append(line)
    if not state_lines:
        return None, None
    latest = state_lines[-1]
    state_match = PLAN_TASK_STATE_RE.search(latest)
    next_match = PLAN_NEXT_STEP_RE.search(latest)
    state = normalize(state_match.group(1)) if state_match else ""
    next_step = next_match.group(1) if next_match else None
    return state, next_step


def main(argv):
    parser = argparse.ArgumentParser(prog="check-handoff.py")
    parser.add_argument("handoff_file", type=Path)
    parser.add_argument("--plan", type=Path, default=None)
    args = parser.parse_args(argv)

    if not args.handoff_file.is_file():
        print(f"FAIL: handoff file not found: {args.handoff_file}")
        return 1
    try:
        raw = args.handoff_file.read_bytes()
    except OSError as exc:
        print(f"FAIL: cannot read handoff {args.handoff_file}: {exc}")
        return 1
    lines = raw.decode("utf-8", errors="replace").splitlines()
    failures = []

    # (a) Header fields, before the first section.
    header = {}
    for line in lines:
        if HEADING_RE.match(line):
            break
        for name, pattern in HEADER_RE.items():
            match = pattern.match(line)
            if match and name not in header:
                header[name] = match.group(1).strip()
    if "date" not in header:
        failures.append("FAIL: handoff header carries no `Date: YYYY-MM-DD`")
    if "plan" not in header or "PLAN.md" not in header.get("plan", ""):
        failures.append(
            "FAIL: handoff header carries no `Plan:` pointer to PLAN.md"
        )
    task_state = normalize(header.get("task_state", ""))
    if task_state not in TASK_STATES:
        failures.append(
            f"FAIL: handoff `Task state:` is {header.get('task_state')!r}, "
            "expected one of: pending, in progress, blocked, done"
        )
    next_step = header.get("next_step", "")
    if not next_step or PLACEHOLDER_RE.fullmatch(next_step):
        failures.append("FAIL: handoff header carries no real `Next step:`")

    # (b)/(c) Required sections with real, pointing content.
    sections = parse_sections(lines)
    for label, heading_re, content_checks in REQUIRED_SECTIONS:
        body = next(
            (body for heading, body in sections if heading_re.search(heading)),
            None,
        )
        if body is None:
            failures.append(f"FAIL: handoff has no `{label}` section")
            continue
        real = content_lines(body)
        if not real:
            failures.append(
                f"FAIL: handoff section `{label}` carries no real "
                "content (empty or template placeholder only; an "
                "explicit \"none — <reason>\" is content)"
            )
            continue
        joined = "\n".join(real)
        for what, pattern in content_checks:
            if not pattern.search(joined):
                failures.append(
                    f"FAIL: handoff section `{label}` does not name {what}"
                )

    # (d) Consistency with PLAN.md §10's latest Task state line.
    if args.plan is not None:
        if not args.plan.is_file():
            failures.append(f"FAIL: plan file not found: {args.plan}")
        else:
            plan_lines = args.plan.read_text(
                encoding="utf-8", errors="replace"
            ).splitlines()
            plan_state, plan_next = plan_section_10_state(plan_lines)
            if plan_state is None:
                failures.append(
                    "FAIL: PLAN.md §10 carries no `Task state:` line to "
                    "check the handoff against"
                )
            else:
                if task_state in TASK_STATES and task_state != plan_state:
                    failures.append(
                        f"FAIL: handoff task state {task_state!r} "
                        f"contradicts PLAN.md §10 latest task state "
                        f"{plan_state!r} (§10 governs)"
                    )
                if plan_next is None:
                    failures.append(
                        "FAIL: PLAN.md §10 latest `Task state:` line "
                        "carries no `next step:` to check the handoff "
                        "against"
                    )
                elif next_step and normalize(next_step) != normalize(plan_next):
                    failures.append(
                        f"FAIL: handoff next step {next_step!r} "
                        f"contradicts PLAN.md §10 next step "
                        f"{plan_next!r} (§10 governs)"
                    )

    if failures:
        print("\n".join(failures))
        return 1
    digest = hashlib.sha256(raw).hexdigest()
    verified = (
        f"handoff complete ({len(REQUIRED_SECTIONS)} required sections), "
        f"sha256: {digest}"
    )
    if args.plan is not None:
        verified += f", task state and next step consistent with {args.plan} §10"
    print(f"OK: {verified}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
