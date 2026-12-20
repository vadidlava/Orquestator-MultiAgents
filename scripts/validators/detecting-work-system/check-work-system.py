#!/usr/bin/env python3
"""Validate a work system / workflow adoption.

Usage:
    python3 check-work-system.py <PLAN.md>

Checks:
  (a) Section 0 exists.
  (b) Section 0 names the detected framework. When a framework is
      detected (not "none"), an active change/unit is linked with a
      non-empty path: a detected framework with no linked change fails.
  (c) Section 0 declares the workflow state explicitly, per work type,
      in the closed vocabulary — one line per type:
          Workflow state (<type>): none
          Workflow state (<type>): proposal (pending validation/approval)
          Workflow state (<type>): agreed version <n> approved on <date>
      (<type> is develop, document, deploy, or another type the project
      defines.) No state line, a state outside the vocabulary, a
      placeholder, or "agreed" without its approval date fails: an
      unapproved workflow is a proposal, not an agreement. Section 0 is
      append-only, so the LAST state line per type is the current one.
  (d) Section 0 records the task's work type and the workflow governing
      it:
          Task work type: <type>
          Workflow governing this task: <type>   (or: none)
      A governing workflow cited by type must be among the agreed
      states and must be the task's own type; citing one that is not
      agreed fails. "none" is the honest intermediate state (no agreed
      workflow governs yet) and passes as such. The OK message repeats
      the states actually found; it never assumes an agreed workflow.

The mechanical structure of a workflow definition itself is checked by
the designing-workflow skill's check-workflow.py.

Exit 0 prints "OK: ...", repeating the workflow states actually found.
Any failure exits 1 and lists each failure.
Only the Python standard library is used; runs on macOS, Linux, Windows.
"""

import re
import sys
from pathlib import Path

HEADING_RE = re.compile(r"^#{1,4}\s+(.*)$")
DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")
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


def is_section0_heading(text):
    return text.startswith("0.") or text.startswith("0 ")


def find_values(block, label):
    """All values after 'label:' in the block, in order (append-only)."""
    pattern = re.compile(rf"^\s*[-*]?\s*{re.escape(label)}\s*:\s*(.*)$")
    values = []
    for line in block:
        m = pattern.match(line)
        if m:
            values.append(m.group(1).strip())
    return values


def find_value(block, label):
    """Value after 'label:' on the LAST matching line, or None.

    Section 0 is append-only: a corrected record is appended, so the
    last line carrying a label is the current one.
    """
    values = find_values(block, label)
    return values[-1] if values else None


# One workflow-state line per work type, in the closed vocabulary:
#   Workflow state (develop): none
#   Workflow state (develop): proposal (pending validation/approval)
#   Workflow state (develop): agreed version 1 approved on 2026-12-09
# An optional note may follow after an em dash.
STATE_LINE_RE = re.compile(
    r"^\s*[-*]?\s*Workflow state\s*\(([\w-]+)\)\s*:\s*(.*)$",
    re.IGNORECASE,
)
STATE_NONE_RE = re.compile(r"^none\b", re.IGNORECASE)
STATE_PROPOSAL_RE = re.compile(
    r"^proposal\s*\(pending validation/approval\)", re.IGNORECASE
)
STATE_AGREED_RE = re.compile(
    r"^agreed\s+version\s+(\d+)\s+approved on\s+(\d{4}-\d{2}-\d{2})\b",
    re.IGNORECASE,
)
STATE_AGREED_NODATE_RE = re.compile(
    r"^agreed\s+version\s+\d+", re.IGNORECASE
)


def parse_workflow_states(block, failures):
    """Current workflow state per work type: {type: (kind, detail)}.

    kind is "none", "proposal" or "agreed"; detail repeats the state as
    recorded. The last state line per type wins (append-only section 0).
    A state outside the closed vocabulary is a failure, not a guess.
    """
    states = {}
    found = False
    for line in block:
        m = STATE_LINE_RE.match(line)
        if not m:
            continue
        found = True
        work_type = m.group(1).lower()
        raw = m.group(2).strip()
        if not raw or PLACEHOLDER_RE.search(raw):
            failures.append(
                f"FAIL: workflow state for '{work_type}' is a placeholder, "
                "not a declared state (none / proposal (pending "
                "validation/approval) / agreed version <n> approved on "
                "<date>)"
            )
            continue
        if STATE_NONE_RE.match(raw):
            states[work_type] = ("none", "none")
        elif STATE_PROPOSAL_RE.match(raw):
            states[work_type] = (
                "proposal", "proposal (pending validation/approval)"
            )
        elif STATE_AGREED_RE.match(raw):
            agreed = STATE_AGREED_RE.match(raw)
            states[work_type] = (
                "agreed",
                f"agreed version {agreed.group(1)} "
                f"approved on {agreed.group(2)}",
            )
        elif STATE_AGREED_NODATE_RE.match(raw):
            # Recorded as claimed, so the governing-workflow check does
            # not double-report this same root cause; the failure below
            # already blocks any OK.
            states[work_type] = ("agreed", raw.split("—")[0].strip())
            failures.append(
                f"FAIL: workflow for '{work_type}' declared as agreed "
                "without the user's approval date — an unapproved "
                "workflow is a proposal, not an agreement"
            )
        else:
            failures.append(
                f"FAIL: workflow state for '{work_type}' is not in the "
                f"closed vocabulary: {raw!r} (expected: none / proposal "
                "(pending validation/approval) / agreed version <n> "
                "approved on <date>)"
            )
    if not found:
        failures.append(
            "FAIL: section 0 declares no workflow state (need one "
            "'Workflow state (<type>): ...' line per work type, in the "
            "closed vocabulary: none / proposal (pending "
            "validation/approval) / agreed version <n> approved on <date>)"
        )
    return states


def check_plan(path):
    failures = []
    text = path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()

    # (a) Section 0 exists.
    block = section_lines(lines, is_section0_heading)
    if block is None:
        return ["FAIL: PLAN.md section 0 (work-definition system) is missing"]

    # (b) Framework named; when one is detected, a change is linked.
    framework = find_value(block, "Framework detected")
    framework_name = None
    if framework is None:
        failures.append("FAIL: section 0 does not name the detected framework")
    else:
        framework_name = framework.split("—")[0].strip()
        if framework_name.lower() != "none":
            linked = find_value(block, "Active change linked")
            if linked is None or not linked or PLACEHOLDER_RE.search(linked):
                failures.append(
                    "FAIL: framework detected but no active change/unit "
                    "is linked in section 0"
                )

    # (c) Workflow state per work type, closed vocabulary.
    states = parse_workflow_states(block, failures)

    # (d) Task work type + governing workflow.
    task_type_raw = find_value(block, "Task work type")
    task_type = None
    if task_type_raw is None:
        failures.append(
            "FAIL: section 0 does not record the task work type "
            "(need a 'Task work type: <type>' line)"
        )
    else:
        task_type = task_type_raw.split()[0].strip(".,;").lower() \
            if task_type_raw.split() else ""
        if not task_type or PLACEHOLDER_RE.search(task_type_raw):
            failures.append(
                "FAIL: task work type in section 0 is a placeholder, "
                "not a declared type"
            )
            task_type = None

    governing_raw = find_value(block, "Workflow governing this task")
    governing = None
    if governing_raw is None:
        failures.append(
            "FAIL: section 0 does not record which workflow governs "
            "this task (need a 'Workflow governing this task: <type>' "
            "line, or 'none' when no agreed workflow governs yet)"
        )
    else:
        governing = governing_raw.split()[0].strip(".,;").lower() \
            if governing_raw.split() else ""
        if not governing or PLACEHOLDER_RE.search(governing_raw):
            failures.append(
                "FAIL: governing workflow in section 0 is a placeholder, "
                "not a declared workflow"
            )
            governing = None
        elif governing != "none":
            state = states.get(governing)
            if state is None or state[0] != "agreed":
                failures.append(
                    f"FAIL: workflow governing this task is cited as "
                    f"'{governing}', which is not among the agreed "
                    "workflow states in section 0"
                )
            elif task_type is not None and governing != task_type:
                failures.append(
                    f"FAIL: task work type is '{task_type}' but the "
                    f"governing workflow cited is '{governing}' — a task "
                    "is governed by the agreed workflow of its own type"
                )

    if failures:
        return failures
    # The OK message repeats the states actually found — never an
    # assumed agreed workflow.
    states_text = ", ".join(
        f"{work_type}={detail}"
        for work_type, (_kind, detail) in sorted(states.items())
    )
    if governing == "none":
        governing_text = "none (no agreed workflow governs this task yet)"
    else:
        governing_text = f"{governing} ({states[governing][1]})"
    return [
        f"OK: section 0 links the work system "
        f"(framework: {framework_name}); workflow states: {states_text}; "
        f"task work type: {task_type}; "
        f"governing workflow: {governing_text}"
    ]


def main(argv):
    if len(argv) != 2:
        print("usage: check-work-system.py <PLAN.md>")
        return 2
    plan = Path(argv[1])
    if not plan.is_file():
        print(f"FAIL: PLAN.md file not found: {plan}")
        return 1
    result = check_plan(plan)

    if result and result[0].startswith("OK"):
        print(result[0])
        return 0
    print("\n".join(result))
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
