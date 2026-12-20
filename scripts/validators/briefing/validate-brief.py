#!/usr/bin/env python3
"""Validate a delegation brief.

Usage:
    python3 validate-brief.py <brief-file>
    python3 validate-brief.py            (reads the brief from stdin)
    python3 validate-brief.py --fixed <fixed-brief-file>

Checks:
  (a) The "Verifiable items" block exists and has at most 6 "- [ ]" lines.
  (b) Every file:line citation exists: the file exists and has at least
      that line. Paths resolve against the working directory first, then
      against the brief file's own directory. A path segment may start
      with a dot (hidden skill/agent folders, e.g. .agents/... or
      .opencode/...): such citations are checked like any other, never
      silently skipped, and a hyphen inside a segment never truncates
      the path.
  (c) The brief contains all 7 element headings (TASK, EXPECTED OUTCOME,
      REQUIRED SKILLS, REQUIRED TOOLS, MUST DO, MUST NOT DO, CONTEXT).
  (d) The brief does not ask for discovery: every file the brief asks the
      subagent to read (a "read <path>" instruction outside the "Pieces
      read", "Design cited" and "Original request (verbatim)" blocks)
      appears in the brief's "Pieces read" block, already read by the
      orchestrator. A file asked to be read that is not listed there is
      flagged as discovery, not transcription. The original-request block
      is excluded from this scan: it quotes the user, it does not instruct
      the subagent to read anything.
  (e) The "Original request (verbatim)" block is present, before the TASK
      heading, and not empty once placeholders (<...>) are removed: the
      user's request quoted complete, or a verbatim excerpt marked
      "Excerpt (verbatim):" with the redaction declared. The validator
      checks the block's presence and position only, never that the quote
      is faithful to the conversation — it cannot see the conversation.

--fixed mode is exempt from check (e): a fixed brief is not born from a
user request but from the closed pre-authorized class, so it carries no
original-request block. --fixed mode checks the FORM of a fixed brief (the closed template for
the pre-authorized pre-flight delegations: a skill validator run, the
architect's read-only content validation of a workflow, a first-contact
validator run). A fixed brief does not go through brief validation — it
is the bootstrap route — so this form check is an audit of the closed
form (run it in evaluation, or on the brief file after the fact), never
a gate before the first dispatch: that gate is what deadlocked. It
rejects an ordinary delegation disguised as pre-flight: a class outside
the closed list, a command that is not one exact command (placeholder,
chaining, redirection, wildcard), an edit or other write asked for, a
missing read-only declaration, a missing literal-output/exit-code
return, or a missing capability-probe field.

Exit 0 prints "OK: N verifiable items, M citations verified" (ordinary
mode) or "OK: fixed brief form valid, class <a|b|c>" (--fixed mode).
Any failure exits 1 and lists each failure.
Only the Python standard library is used; runs on macOS, Linux, Windows.
"""

import re
import sys
from pathlib import Path

MAX_ITEMS = 6

ELEMENTS = [
    "task",
    "expected outcome",
    "required skills",
    "required tools",
    "must do",
    "must not do",
    "context",
]

# A path segment: an optional leading dot (hidden folders such as
# .agents or .opencode) then word characters and hyphens, with further
# dotted parts allowed (file names). Bounded on purpose: a segment is
# never ".." and never a bare dot, so prose punctuation is not a path.
_SEGMENT = r"\.?[\w-]+(?:\.[\w-]+)*"
_PATH = _SEGMENT + r"(?:/" + _SEGMENT + r")*\.[A-Za-z0-9]{1,10}"
# A citation is <path with an extension>:<line number>, e.g.
# src/routes/user.js:99 or .agents/skills/briefing/SKILL.md:12. The
# lookbehind also excludes "-": without it, a hyphen inside a leading
# dotted segment (.hidden-dir/file.md) let the match start after the
# hyphen and silently truncated the path to dir/file.md.
CITATION_RE = re.compile(r"(?<![\w/.-])(" + _PATH + r"):(\d+)\b")
ITEM_RE = re.compile(r"^\s*-\s*\[\s\]\s")
HEADING_RE = re.compile(r"^#{1,4}\s+(.*)$")
# A "read <path>" instruction: the brief asks the subagent to read a file.
# "the"/"file" before the path is optional; "re-read" matches too.
READ_RE = re.compile(
    r"\bread\s+(?:(?:the|file)\s+)?(" + _PATH + r")(?![\w/-])",
    re.IGNORECASE,
)
# A bare file path with an extension, for the "Pieces read" block.
PATH_RE = re.compile(r"(?<![\w/.-])" + _PATH + r"(?![\w/-])")


def heading_text(line):
    """Normalised text of a heading line, or None if not a heading."""
    m = HEADING_RE.match(line)
    if not m:
        return None
    return re.sub(r"^[\s#*\d.\-]+", "", m.group(1)).strip().lower()


def is_items_block_heading(line):
    text = heading_text(line)
    return text is not None and "verifiable items" in text


def find_items_block(lines):
    """Return the lines of the Verifiable items block, or None if missing."""
    start = None
    for i, line in enumerate(lines):
        if is_items_block_heading(line):
            start = i
            break
    if start is None:
        return None
    block = []
    for line in lines[start + 1:]:
        if HEADING_RE.match(line):
            break
        block.append(line)
    return block


def is_pieces_read_heading(line):
    text = heading_text(line)
    return text is not None and "pieces read" in text


def is_design_cited_heading(line):
    text = heading_text(line)
    return text is not None and "design cited" in text


def is_original_request_heading(line):
    text = heading_text(line)
    return text is not None and text.startswith("original request")


def check_original_request(lines):
    """Check (e): block present, before TASK, not empty (no placeholders).

    Returns a failure message, or None when the block is in order.
    Presence and position only: fidelity to the conversation is not
    checkable here.
    """
    start = None
    task_at = None
    for i, line in enumerate(lines):
        text = heading_text(line)
        if text is None:
            continue
        if start is None and text.startswith("original request"):
            start = i
        if task_at is None and text.startswith("task"):
            task_at = i
    if start is None:
        return ("FAIL: 'Original request (verbatim)' block is missing "
                "(quote the user's request verbatim, or a marked "
                "verbatim excerpt with the redaction declared, before "
                "the TASK element)")
    if task_at is not None and start > task_at:
        return ("FAIL: 'Original request (verbatim)' block comes after "
                "the TASK heading; it belongs before TASK, so the task "
                "is read against the request it derives from")
    body = []
    for line in lines[start + 1:]:
        if HEADING_RE.match(line):
            break
        body.append(line)
    text = "\n".join(body)
    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)
    text = re.sub(r"<[^>]*>", "", text)  # placeholders do not count
    text = re.sub(r"(?im)^\s*excerpt\s*\(verbatim\)\s*:", "", text)
    if not re.search(r"[\w]", text):
        return ("FAIL: 'Original request (verbatim)' block is empty "
                "(placeholders do not count; quote the user's request "
                "verbatim, or a marked verbatim excerpt)")
    return None


def find_pieces_read(lines):
    """Return the set of files listed in the "Pieces read" block.

    Each entry is stored both as written and by basename, so a brief that
    cites a path by a shorter form still matches. Returns an empty set
    when the block is missing.
    """
    start = None
    for i, line in enumerate(lines):
        if is_pieces_read_heading(line):
            start = i
            break
    if start is None:
        return set()
    pieces = set()
    for line in lines[start + 1:]:
        if HEADING_RE.match(line):
            break
        for path_text in PATH_RE.findall(line):
            pieces.add(path_text)
            pieces.add(Path(path_text).name)
    return pieces


def find_read_requests(lines):
    """Return the files the brief asks the subagent to read.

    Scans every line except those inside the "Pieces read", "Design
    cited" and "Original request (verbatim)" blocks: the first lists
    what was already read, the second quotes the design, the third
    quotes the user — none of them asks the subagent to read anything.
    """
    asked = []
    excluded = False
    for line in lines:
        if HEADING_RE.match(line):
            excluded = (is_pieces_read_heading(line)
                        or is_design_cited_heading(line)
                        or is_original_request_heading(line))
            continue
        if excluded:
            continue
        for path_text in READ_RE.findall(line):
            asked.append(path_text)
    return asked


def find_missing_elements(lines):
    found = set()
    for line in lines:
        text = heading_text(line)
        if text is None:
            continue
        for element in ELEMENTS:
            if text.startswith(element):
                found.add(element)
    return [e for e in ELEMENTS if e not in found]


def resolve(path_text, brief_dir):
    """Resolve a cited path: working directory first, then the brief's dir."""
    path = Path(path_text)
    if path.is_file():
        return path
    if brief_dir is not None:
        candidate = brief_dir / path_text
        if candidate.is_file():
            return candidate
    return path


# --- fixed brief (pre-flight) form check --------------------------------
# The closed pre-flight class: (a) a skill validator run, (b) the
# architect's read-only content validation of a workflow, (c) a
# first-contact validator run. Never extended by analogy.
FIXED_CLASSES = {"a", "b", "c"}
FIXED_FIELD_RE = re.compile(r"^\s*-\s*([^:]+):\s*(.*)$")
# One exact command: no chaining, redirection, substitution or wildcard.
INEXACT_COMMAND_RE = re.compile(r"(;|&&|\|\||[|<>`]|\$\(|[*?])")
# Write/action verbs that turn a "fixed" brief into an ordinary
# delegation. Scanned only where work is asked for (Task, Exact command,
# MUST DO), never in MUST NOT DO, where they are forbidden.
DISGUISED_ACTION_RE = re.compile(
    r"\b(edit|write|create|delete|remove|modify|fix|implement|install|"
    r"download|delegate|commit|push|refactor|rename)\b",
    re.IGNORECASE,
)


def fixed_fields(lines):
    """Labelled fields of a fixed brief; continuation lines are folded in."""
    fields = {}
    current = None
    for line in lines:
        m = FIXED_FIELD_RE.match(line)
        if m and not line.lstrip().startswith("- ["):
            current = m.group(1).strip().lower()
            fields.setdefault(current, m.group(2).strip())
        elif current and line.startswith((" ", "\t")) and line.strip():
            fields[current] = (fields[current] + " " + line.strip()).strip()
        elif HEADING_RE.match(line):
            current = None
    return fields


def check_fixed_brief(text):
    """Return (failures, pre-flight class or None) for a fixed brief."""
    lines = text.splitlines()
    fields = fixed_fields(lines)
    failures = []

    def field(label):
        return fields.get(label, "")

    def require(label, what):
        value = field(label)
        if not value:
            failures.append(f"FAIL: fixed brief has no '{label}' field ({what})")
        elif "<" in value and ">" in value:
            failures.append(
                f"FAIL: fixed brief '{label}' field is still a placeholder"
            )
        return value

    # Closed class.
    class_raw = require("pre-flight class", "a, b or c")
    cls = class_raw.split()[0].strip(".,;:").lower() if class_raw.split() else ""
    if cls.startswith("<"):
        cls = ""  # placeholder already reported by require()
    if cls and cls not in FIXED_CLASSES:
        failures.append(
            f"FAIL: pre-flight class {cls!r} is not in the closed class "
            "(a: skill validator run; b: architect's read-only workflow "
            "content validation; c: first-contact validator run) — the "
            "class is never extended by analogy"
        )
        cls = ""

    require("task", "what is run or validated")
    require("file to check", "the one file checked or validated")
    require("working directory", "where the command runs")

    # Exact command: one verbatim command for classes a/c; class b runs
    # no command at all.
    command = require("exact command", "one exact command, or none for class b")
    if command and "<" not in command:
        if cls in ("a", "c"):
            m = re.match(r"^`([^`]+)`$", command)
            if not m:
                failures.append(
                    "FAIL: exact command is not one verbatim command in "
                    "backticks — an inexact command is an ordinary "
                    "delegation, not a fixed brief"
                )
            elif INEXACT_COMMAND_RE.search(m.group(1)):
                failures.append(
                    "FAIL: exact command is not one exact command "
                    "(chaining, redirection, substitution or wildcard): "
                    f"{m.group(1)!r}"
                )
        elif cls == "b" and not command.lower().startswith("none"):
            failures.append(
                "FAIL: class b is read-only content validation and runs "
                "no command; the exact command must be 'none'"
            )

    # Read-only declaration, verbatim in substance.
    readonly = field("read-only").lower()
    if not all(
        phrase in readonly
        for phrase in ("no edits", "no network", "no further delegation")
    ):
        failures.append(
            "FAIL: fixed brief lacks the read-only declaration "
            "('no edits, no network, no further delegation')"
        )

    # Return: literal output + exit code (verdict + evidence for class b).
    ret = field("return").lower()
    if cls == "b":
        if "verdict" not in ret or "evidence" not in ret:
            failures.append(
                "FAIL: class b return must be the verdict with its "
                "evidence as file:line citations"
            )
    elif "literal output" not in ret or "exit code" not in ret:
        failures.append(
            "FAIL: fixed brief return must be the literal output and "
            "the exit code, nothing paraphrased"
        )

    # Capability probe fields: present even when the answer is
    # "not measured" — never faked, never silently absent.
    for label in ("effective shell/os", "resolved model",
                  "declared but not measured"):
        require(label, "capability probe; 'not measured' when unexposed")

    # Disguise scan: work asked for must stay read-only.
    asked = [field("task"), field("exact command")]
    in_must_do = False
    for line in lines:
        if HEADING_RE.match(line):
            heading = heading_text(line) or ""
            in_must_do = heading.startswith("must do")
            continue
        if in_must_do:
            asked.append(line)
    for chunk in asked:
        m = DISGUISED_ACTION_RE.search(chunk)
        if m:
            failures.append(
                f"FAIL: fixed brief asks for {m.group(1)!r} — a write or "
                "ordinary task disguised as pre-flight; it needs an "
                "ordinary, validated brief"
            )
            break

    return failures, cls or None



def main(argv):
    if len(argv) == 3 and argv[1] == "--fixed":
        fixed_path = Path(argv[2])
        if not fixed_path.is_file():
            print(f"FAIL: fixed brief file not found: {fixed_path}")
            return 1
        failures, cls = check_fixed_brief(
            fixed_path.read_text(encoding="utf-8", errors="replace")
        )
        if failures:
            print("\n".join(failures))
            return 1
        print(f"OK: fixed brief form valid, class {cls}")
        return 0
    if len(argv) > 2:
        print("usage: validate-brief.py [<brief-file>] | "
              "validate-brief.py --fixed <fixed-brief-file>")
        return 2
    if len(argv) == 2:
        brief_path = Path(argv[1])
        if not brief_path.is_file():
            print(f"FAIL: brief file not found: {brief_path}")
            return 1
        text = brief_path.read_text(encoding="utf-8", errors="replace")
        brief_dir = brief_path.resolve().parent
    else:
        text = sys.stdin.read()
        brief_dir = None

    lines = text.splitlines()
    failures = []

    # (a) Verifiable items block: present, at most MAX_ITEMS items.
    block = find_items_block(lines)
    if block is None:
        failures.append("FAIL: 'Verifiable items' block is missing")
        item_count = 0
    else:
        item_count = sum(1 for line in block if ITEM_RE.match(line))
        if item_count > MAX_ITEMS:
            failures.append(
                f"FAIL: {item_count} verifiable items, max is {MAX_ITEMS} "
                "(split the work into phases)"
            )

    # (b) Every file:line citation exists and reaches that line.
    citations = CITATION_RE.findall(text)
    verified = 0
    seen = set()
    for path_text, line_no in citations:
        key = (path_text, line_no)
        if key in seen:
            continue
        seen.add(key)
        target = resolve(path_text, brief_dir)
        if not target.is_file():
            failures.append(f"FAIL: cited file does not exist: {path_text}")
            continue
        try:
            total = sum(1 for _ in target.open(encoding="utf-8", errors="replace"))
        except OSError as exc:
            failures.append(f"FAIL: cannot read cited file {path_text}: {exc}")
            continue
        if total < int(line_no):
            failures.append(
                f"FAIL: {path_text} has {total} lines, no line {line_no}"
            )
        else:
            verified += 1

    # (c) All 7 element headings present.
    for element in find_missing_elements(lines):
        failures.append(f"FAIL: missing element heading: {element}")

    # (d) No discovery: every file the brief asks the subagent to read must
    # appear in the "Pieces read" block (already read by the orchestrator).
    pieces = find_pieces_read(lines)
    seen_asked = set()
    for path_text in find_read_requests(lines):
        if path_text in seen_asked:
            continue
        seen_asked.add(path_text)
        if path_text not in pieces and Path(path_text).name not in pieces:
            failures.append(
                f"FAIL: brief asks the subagent to read {path_text}, "
                'which is not in "Pieces read" — transcribe, don\'t '
                "delegate discovery"
            )

    # (e) The original request is quoted verbatim before TASK.
    original_failure = check_original_request(lines)
    if original_failure:
        failures.append(original_failure)

    if failures:
        print("\n".join(failures))
        return 1
    print(f"OK: {item_count} verifiable items, {verified} citations verified")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
