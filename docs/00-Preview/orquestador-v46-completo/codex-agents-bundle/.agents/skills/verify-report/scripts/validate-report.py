#!/usr/bin/env python3
"""Validate a subagent's report from evidence.

Usage:
    python3 validate-report.py citations <report-file>
    python3 validate-report.py recount --artifact <file> --pattern <regex>
        --reported <n> [--checked-pattern <regex>]
    python3 validate-report.py plan-guard --before <file> --after <file>
        [--archive-manifest <file>]
    python3 validate-report.py self-conformance <plan-file>

citations:    extract every file:line citation from the report and check that
          each one exists (the file exists and has at least that line).
          Fails if the report has no citations at all.
recount: count the lines of the artifact matching --pattern and compare
          the count with --reported. With --checked-pattern, count the
          marked subset too and compare --reported against that subset;
          the main pattern count is printed as the total for context.
plan-guard: compare a PLAN.md before and after an edit. New entries are
          appended; an existing line that changed or disappeared fails
          unless a new line in the after file is a correction entry that
          cites the old row (the line contains "correction" and quotes
          the old row's text). A plan file whose history was rewritten
          has lost the evidence its later verifications stand on. With
          --archive-manifest (the optimizing-plan procedure's manifest),
          a removed or changed line is also admitted when it appears
          verbatim in the history file the manifest names AND the
          manifest records the user's approval (`Approved by user: yes`
          with a date and the approval quoted verbatim); an unapproved
          manifest, or a removed line absent from that history file,
          fails. Without the option, behaviour is unchanged: archiving
          is the single closed exception to append-only, never an
          analogy other edits may borrow.
self-conformance: check a PLAN.md against itself, mechanically, using
          only the PLAN.md template's own structure and rules: (C1) the
          sections 0-12 are present, in order, with the template's
          headers; (C2) every §4 step names its workflow stage (the
          step carries a `stage:` marker); (C3) every §4 step names its
          owner role (an `owner:` marker); (C4) every file path named
          in §4 appears in §3 Evidence; (C5) every §4 step has a
          `Done when:` clause; (C6) every §4 step is covered by at
          least one §5 criterion (the criterion carries a `covers:`
          marker naming the step IDs it covers — a step's ID is its
          number, e.g. 4.1); (C7) every §5 criterion carries a
          `covers:` marker and every step ID it cites exists in §4;
          (C8) when §0 detects a framework, every §4 step carries its
          framework change and task in the machine-readable form
          `change: <slug> task: <slug>`; (C9) the cited change appears
          in §0 (the active-change link) and the cited task is
          non-empty; (C10) §0 carries a first-contact record: a
          `First contact:` line with a date (YYYY-MM-DD) and the
          definition version (vNN), and the four detections — stack,
          work-definition system, team evaluated — each marked `[x]`,
          plus the workflow detection recorded honestly by its state:
          `[x]` only when the workflow is agreed, or `[ ]` with an
          explicit intermediate state (proposal (pending
          validation/approval), or none). A `[x]` over a proposal/none
          state is a false tick and fails; (C11) §10 carries a `Task state:` line whose
          latest state is pending, in progress, blocked or done;
          (C12) that line carries an `updated:` date (YYYY-MM-DD).
          This is the mechanical subset of conformance-pass
          check (5): it does NOT check the semantic reading ("same
          artifact, same terms") — that stays a human check — and it
          does NOT judge whether a cited change/task are the RIGHT
          ones, or whether a criterion's wording matches its steps.
          Only path-like tokens (containing a slash and a file
          extension) are cross-checked in C4; directories and API
          names are not checked mechanically. A plan whose §0 says
          "Framework detected: none" has no framework: C8/C9 do not
          apply to it.

Exit 0 on success, 1 listing each failure.
Only the Python standard library is used; runs on macOS, Linux, Windows.
"""

import argparse
import difflib
import re
import sys
from collections import Counter
from pathlib import Path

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
# hyphen and silently truncated the path to dir/file.md; a leading
# dotted segment without a hyphen (.agents/...) was skipped entirely.
CITATION_RE = re.compile(r"(?<![\w/.-])(" + _PATH + r"):(\d+)\b")


def resolve(path_text, base_dir):
    """Resolve a cited path: working directory first, then the report's dir."""
    path = Path(path_text)
    if path.is_file():
        return path
    if base_dir is not None:
        candidate = base_dir / path_text
        if candidate.is_file():
            return candidate
    return path


def count_lines(path):
    with path.open(encoding="utf-8", errors="replace") as handle:
        return sum(1 for _ in handle)


def check_citations(report_path):
    if not report_path.is_file():
        print(f"FAIL: report file not found: {report_path}")
        return 1
    text = report_path.read_text(encoding="utf-8", errors="replace")
    citations = CITATION_RE.findall(text)
    if not citations:
        print("FAIL: no file:line citations found — a report needs "
              "file:line evidence to be verified")
        return 1
    failures = []
    verified = 0
    seen = set()
    base_dir = report_path.resolve().parent
    for path_text, line_no in citations:
        key = (path_text, line_no)
        if key in seen:
            continue
        seen.add(key)
        target = resolve(path_text, base_dir)
        if not target.is_file():
            failures.append(f"FAIL: cited file does not exist: {path_text}")
            continue
        try:
            total = count_lines(target)
        except OSError as exc:
            failures.append(f"FAIL: cannot read cited file {path_text}: {exc}")
            continue
        if total < int(line_no):
            failures.append(
                f"FAIL: {path_text} has {total} lines, no line {line_no}"
            )
        else:
            verified += 1
    if failures:
        print("\n".join(failures))
        return 1
    print(f"OK: {verified} citations verified in {report_path}")
    return 0


def check_recount(artifact, pattern, reported, checked_pattern):
    if not artifact.is_file():
        print(f"FAIL: artifact not found: {artifact}")
        return 1
    try:
        main_re = re.compile(pattern)
    except re.error as exc:
        print(f"FAIL: invalid --pattern regex: {exc}")
        return 1
    checked_re = None
    if checked_pattern is not None:
        try:
            checked_re = re.compile(checked_pattern)
        except re.error as exc:
            print(f"FAIL: invalid --checked-pattern regex: {exc}")
            return 1
    try:
        lines = artifact.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError as exc:
        print(f"FAIL: cannot read artifact {artifact}: {exc}")
        return 1
    main_count = sum(1 for line in lines if main_re.search(line))
    if checked_re is not None:
        checked_count = sum(1 for line in lines if checked_re.search(line))
        if checked_count != reported:
            print(f"FAIL: counted {checked_count} (subset) of {main_count} (total) "
                  f"in {artifact}, but reported {reported}")
            return 1
        print(f"OK: counted {checked_count} (subset) of {main_count} (total), "
              f"reported {reported} — match")
        return 0
    if main_count != reported:
        print(f"FAIL: counted {main_count} in {artifact}, but reported {reported}")
        return 1
    print(f"OK: counted {main_count}, reported {reported} — match")
    return 0


def main(argv):
    parser = argparse.ArgumentParser(prog="validate-report.py")
    sub = parser.add_subparsers(dest="mode", required=True)
    citations = sub.add_parser("citations", help="check file:line citations in a report")
    citations.add_argument("report_file", type=Path)
    recount = sub.add_parser("recount", help="recount a reported number")
    recount.add_argument("--artifact", type=Path, required=True)
    recount.add_argument("--pattern", required=True)
    recount.add_argument("--reported", type=int, required=True)
    recount.add_argument("--checked-pattern", default=None)
    guard = sub.add_parser(
        "plan-guard", help="check a PLAN.md edit is append-only"
    )
    conform = sub.add_parser(
        "self-conformance", help="check a PLAN.md against itself"
    )
    conform.add_argument("plan_file", type=Path)
    guard.add_argument("--before", type=Path, required=True)
    guard.add_argument("--after", type=Path, required=True)
    guard.add_argument(
        "--archive-manifest", type=Path, default=None,
        help="user-approved archive manifest (optimizing-plan): removed "
             "lines verbatim in its history file are admitted",
    )
    args = parser.parse_args(argv)
    if args.mode == "citations":
        return check_citations(args.report_file)
    if args.mode == "plan-guard":
        return check_plan_guard(args.before, args.after, args.archive_manifest)
    if args.mode == "self-conformance":
        return check_self_conformance(args.plan_file)
    return check_recount(
        args.artifact, args.pattern, args.reported, args.checked_pattern
    )


def cites_correction(old_line, new_line):
    """True if new_line is a correction entry citing old_line.

    A correction entry contains the word "correction" and quotes the old
    row's text (the whole stripped row, or its first 40 characters when
    the row is long).
    """
    if "correction" not in new_line.lower():
        return False
    old = old_line.strip().lower()
    new = new_line.lower()
    return old in new or old[:40] in new


# --- plan-guard archive manifest (v46, optimizing-plan) ------------------
# The manifest format is defined by the optimizing-plan skill
# (assets/manifest-template.md). plan-guard reads only what it needs:
# the history file it names and the recorded user approval.
ARCHIVE_FIELD_RE = re.compile(r"^-\s*Archive:\s*(\S+)", re.IGNORECASE)
APPROVED_FIELD_RE = re.compile(
    r"^-\s*Approved by user:\s*(.*)$", re.IGNORECASE
)
APPROVAL_RE = re.compile(
    r"^yes\b.*\b\d{4}-\d{2}-\d{2}\b.*\"[^\"]+\"", re.IGNORECASE
)


def load_archive_manifest(manifest_path, before):
    """Return (Counter of history lines, history path) or (None, failure).

    The history path is resolved from the working directory first, then
    relative to the manifest's folder and its parent, then the before
    file's folder and its parent.
    """
    if not manifest_path.is_file():
        return None, f"FAIL: archive manifest not found: {manifest_path}"
    try:
        manifest_lines = manifest_path.read_text(
            encoding="utf-8", errors="replace"
        ).splitlines()
    except OSError as exc:
        return None, f"FAIL: cannot read archive manifest {manifest_path}: {exc}"
    archive_declared = None
    approval = None
    for line in manifest_lines:
        match = ARCHIVE_FIELD_RE.match(line)
        if match and archive_declared is None:
            archive_declared = match.group(1).strip().strip("`")
        match = APPROVED_FIELD_RE.match(line)
        if match and approval is None:
            approval = match.group(1).strip()
    if approval is None or not APPROVAL_RE.search(approval):
        return None, (
            "FAIL: archive manifest does not record the user's approval "
            f"({approval!r}); expected `Approved by user: yes — "
            "YYYY-MM-DD — \"<verbatim approval>\"` — an unapproved "
            "manifest admits no removed row"
        )
    if not archive_declared:
        return None, (
            "FAIL: archive manifest names no history file "
            "(expected an `Archive:` line)"
        )
    declared = Path(archive_declared)
    candidates = [
        declared,
        manifest_path.resolve().parent / declared,
        manifest_path.resolve().parent.parent / declared,
        before.resolve().parent / declared,
        before.resolve().parent.parent / declared,
    ]
    history_path = next((c for c in candidates if c.is_file()), None)
    if history_path is None:
        return None, (
            f"FAIL: history file named by the archive manifest not "
            f"found: {archive_declared}"
        )
    try:
        history_lines = history_path.read_text(
            encoding="utf-8", errors="replace"
        ).splitlines()
    except OSError as exc:
        return None, f"FAIL: cannot read history file {history_path}: {exc}"
    return (Counter(history_lines), history_path), None


def check_plan_guard(before, after, archive_manifest=None):
    if not before.is_file():
        print(f"FAIL: before file not found: {before}")
        return 1
    if not after.is_file():
        print(f"FAIL: after file not found: {after}")
        return 1
    try:
        before_lines = before.read_text(
            encoding="utf-8", errors="replace"
        ).splitlines()
        after_lines = after.read_text(
            encoding="utf-8", errors="replace"
        ).splitlines()
    except OSError as exc:
        print(f"FAIL: cannot read plan file: {exc}")
        return 1
    history = None
    history_path = None
    if archive_manifest is not None:
        loaded, failure = load_archive_manifest(archive_manifest, before)
        if failure is not None:
            print(failure)
            return 1
        history, history_path = loaded
    matcher = difflib.SequenceMatcher(
        None, before_lines, after_lines, autojunk=False
    )
    changed_old = []
    new_lines = []
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag in ("delete", "replace"):
            changed_old.extend(
                line for line in before_lines[i1:i2] if line.strip()
            )
        if tag in ("insert", "replace"):
            new_lines.extend(after_lines[j1:j2])
    failures = []
    corrected = 0
    archived = 0
    for old_line in changed_old:
        if any(cites_correction(old_line, new) for new in new_lines):
            corrected += 1
        elif history is not None and history[old_line] > 0:
            # Verbatim in the approved manifest's history file; each
            # history occurrence admits one removed occurrence.
            history[old_line] -= 1
            archived += 1
        elif history is not None:
            failures.append(
                "FAIL: PLAN.md row removed or changed, with no "
                "correction entry citing it and no verbatim copy in "
                f'the archive history {history_path}: "{old_line.strip()}"'
            )
        else:
            failures.append(
                "FAIL: PLAN.md row changed without a correction entry "
                f'citing the old row: "{old_line.strip()}"'
            )
    if failures:
        print("\n".join(failures))
        return 1
    if not changed_old:
        print("OK: PLAN.md edit is append-only (no existing row changed)")
    elif archived and corrected:
        print(f"OK: PLAN.md edit is append-only ({corrected} row(s) "
              f"corrected with a citing entry, {archived} row(s) "
              f"archived verbatim in {history_path} under the "
              "user-approved manifest)")
    elif archived:
        print(f"OK: PLAN.md edit is append-only ({archived} row(s) "
              f"archived verbatim in {history_path} under the "
              "user-approved manifest)")
    else:
        print(f"OK: PLAN.md edit is append-only ({len(changed_old)} row(s) "
              "changed, each with a citing correction entry)")
    return 0


# --- self-conformance (v40, H5) -----------------------------------------
# The PLAN.md template's own section headers, in order.
PLAN_SECTIONS = [
    (0, "Work-definition system"),
    (1, "Objective"),
    (2, "Out of scope"),
    (3, "Evidence"),
    (4, "Steps"),
    (5, "Acceptance criteria"),
    (6, "Verification"),
    (7, "Risks and open questions"),
    (8, "Rollback"),
    (9, "Team evaluation"),
    (10, "Resumable state"),
    (11, "Learning from this plan"),
    (12, "Quality gate and gap-check"),
]

SECTION_RE = re.compile(r"^##\s+(\d+)\.\s+(.+?)\s*$")
STEP_RE = re.compile(r"^\s*- \[[ xX]\]\s+4\.(\d+)\b")
CRITERION_RE = re.compile(r"^\s*- \[[ xX]\]\s+")
COVERS_RE = re.compile(r"covers:\s*([0-9.,\s]+?)(?:\s*[—–·]|$)", re.IGNORECASE | re.MULTILINE)
STEP_ID_RE = re.compile(r"4\.(\d+)\b")
CHANGE_RE = re.compile(r"change:\s*([A-Za-z0-9_][\w./-]*)", re.IGNORECASE)
TASK_RE = re.compile(r"task:\s*([^\s,;·—]+)", re.IGNORECASE)
FRAMEWORK_NONE_RE = re.compile(r"framework detected:\s*none\b", re.IGNORECASE)
DATE_RE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
FIRST_CONTACT_RE = re.compile(r"first contact:", re.IGNORECASE)
DEFINITION_VERSION_RE = re.compile(r"\bv\d+\b", re.IGNORECASE)
# The first-contact detections, each on its own marked line in §0. The
# workflow detection is special: it is recorded by its state, so an
# honest intermediate state (proposal/none) stays `[ ]` and a `[x]`
# over it is a false tick.
FIRST_CONTACT_DETECTIONS = [
    "stack",
    "work-definition system",
    "team evaluated",
]
CHECKED_RE = re.compile(r"-\s*\[x\]", re.IGNORECASE)
UNCHECKED_RE = re.compile(r"-\s*\[\s\]", re.IGNORECASE)
WORKFLOW_INTERMEDIATE_RE = re.compile(
    r"proposal\s*\(pending validation/approval\)"
    r"|workflow[^\r\n]*:\s*none\b"
    r"|:\s*none\b[^\r\n]*workflow",
    re.IGNORECASE,
)
TASK_STATE_RE = re.compile(r"task state:\s*(.+?)(?:\s*[—–·;]|$)", re.IGNORECASE)
TASK_STATES = {"pending", "in progress", "blocked", "done"}
UPDATED_DATE_RE = re.compile(r"updated:\s*\d{4}-\d{2}-\d{2}\b", re.IGNORECASE)
# A file path: directory parts plus a file extension, e.g. src/auth/login.ts.
# The slash requirement keeps bare words and domain names out of the check.
PATH_RE = re.compile(
    r"(?<![\w/.-])([\w.-]+(?:/[\w.-]+)+?\.[A-Za-z0-9]{1,10})(?::\d+)?(?![\w./-])"
)


def parse_sections(lines):
    """Split a plan into (number, title, body lines) per `## N.` header."""
    sections = []
    current = None
    for line in lines:
        match = SECTION_RE.match(line)
        if match:
            current = (int(match.group(1)), match.group(2), [])
            sections.append(current)
        elif current is not None:
            current[2].append(line)
    return sections


def step_blocks(section_body):
    """Split a §4 body into step blocks: (step number, joined block text)."""
    steps = []
    current = None
    for line in section_body:
        match = STEP_RE.match(line)
        if match:
            current = (match.group(1), [line])
            steps.append(current)
        elif current is not None:
            current[1].append(line)
    return [(number, "\n".join(block)) for number, block in steps]


def criterion_blocks(section_body):
    """Split a §5 body into criterion blocks: joined block text each."""
    blocks = []
    current = None
    for line in section_body:
        if CRITERION_RE.match(line):
            current = [line]
            blocks.append(current)
        elif current is not None:
            current.append(line)
    return ["\n".join(block) for block in blocks]


def normalize_path(path_text):
    """Strip a leading ./ or / so `src/x.ts` and `./src/x.ts` compare equal."""
    path_text = path_text.strip().strip("`").strip()
    while path_text.startswith("./"):
        path_text = path_text[2:]
    return path_text.lstrip("/")


def extract_paths(text):
    """Path-like tokens in text, normalized; URLs are never paths."""
    found = set()
    for token in PATH_RE.findall(text):
        if token.startswith(("http://", "https://")):
            continue
        found.add(normalize_path(token))
    return found


def check_self_conformance(plan_file):
    if not plan_file.is_file():
        print(f"FAIL: plan file not found: {plan_file}")
        return 1
    try:
        lines = plan_file.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError as exc:
        print(f"FAIL: cannot read plan file {plan_file}: {exc}")
        return 1
    failures = []
    sections = parse_sections(lines)

    # C1: sections 0-12 present, in order, with the template's headers.
    expected = [(n, t) for n, t in PLAN_SECTIONS]
    got = [(n, t) for n, t, _ in sections]
    got_numbers = [n for n, _ in got]
    want_numbers = [n for n, _ in expected]
    missing = [n for n in want_numbers if n not in got_numbers]
    if missing:
        failures.append(
            "FAIL: C1 plan is missing section(s): "
            + ", ".join(f"§{n}" for n in missing)
        )
    extra = [n for n in got_numbers if n not in want_numbers]
    if extra:
        failures.append(
            "FAIL: C1 plan has unexpected section(s): "
            + ", ".join(f"§{n}" for n in extra)
        )
    if len(got_numbers) != len(set(got_numbers)):
        failures.append("FAIL: C1 plan repeats a section number")
    if got_numbers != sorted(got_numbers):
        failures.append("FAIL: C1 sections are out of order")
    want_title = dict(expected)
    for got_n, got_t in got:
        if got_n in want_title and not got_t.startswith(want_title[got_n]):
            failures.append(
                f"FAIL: C1 §{got_n} header is {got_t!r}, expected it to "
                f"start with {want_title[got_n]!r}"
            )
    by_number = {n: body for n, _, body in sections}
    if 4 not in by_number:
        print("\n".join(failures) if failures else "FAIL: C1 no §4 Steps section")
        return 1
    steps = step_blocks(by_number[4])
    if not steps:
        failures.append("FAIL: §4 has no numbered steps (expected `- [ ] 4.N ...`)")

    # C2/C3/C5: each step names its stage, its owner, and its Done when.
    for number, block in steps:
        lowered = block.lower()
        if "stage:" not in lowered:
            failures.append(
                f"FAIL: C2 step 4.{number} names no workflow stage "
                "(expected a `stage:` marker)"
            )
        if "owner:" not in lowered:
            failures.append(
                f"FAIL: C3 step 4.{number} names no owner role "
                "(expected an `owner:` marker)"
            )
        if "done when:" not in lowered:
            failures.append(
                f"FAIL: C5 step 4.{number} has no `Done when:` clause"
            )

    # C4: every file path named in §4 appears in §3 Evidence.
    if 3 in by_number:
        evidence_paths = extract_paths("\n".join(by_number[3]))
        step_paths = extract_paths("\n".join(by_number[4]))
        for path_text in sorted(step_paths - evidence_paths):
            failures.append(
                f"FAIL: C4 file named in §4 but not in §3 Evidence: {path_text}"
            )
    else:
        failures.append("FAIL: C1 no §3 Evidence section to check §4 files against")

    # C6/C7: §5 criteria cover §4 steps (covers: marker, step IDs as 4.N).
    step_ids = {f"4.{number}" for number, _ in steps}
    criteria = criterion_blocks(by_number[5]) if 5 in by_number else []
    if 5 not in by_number:
        failures.append("FAIL: C1 no §5 Acceptance criteria section")
    covered = set()
    for block in criteria:
        lowered = block.lower()
        if "covers:" not in lowered:
            failures.append(
                "FAIL: C7 §5 criterion carries no `covers:` marker: "
                f"{block.strip().splitlines()[0][:80]!r}"
            )
            continue
        match = COVERS_RE.search(block)
        cited = set()
        if match:
            cited = {f"4.{n}" for n in STEP_ID_RE.findall(match.group(1))}
        for cited_id in sorted(cited - step_ids):
            failures.append(
                f"FAIL: C7 §5 criterion cites step {cited_id}, "
                "which does not exist in §4"
            )
        covered |= cited & step_ids
    for step_id in sorted(step_ids - covered):
        failures.append(
            f"FAIL: C6 §4 step {step_id} is covered by no §5 criterion "
            "(expected a `covers:` marker naming it)"
        )

    # C8/C9: framework change+task citations per §4 step (only when §0
    # detects a framework; "Framework detected: none" skips both).
    section_zero = "\n".join(by_number.get(0, []))
    if not FRAMEWORK_NONE_RE.search(section_zero):
        for number, block in steps:
            lowered = block.lower()
            if "change:" not in lowered or "task:" not in lowered:
                failures.append(
                    f"FAIL: C8 step 4.{number} carries no framework "
                    "change/task citation (expected `change: <slug> "
                    "task: <slug>`)"
                )
                continue
            change_match = CHANGE_RE.search(block)
            task_match = TASK_RE.search(block)
            if change_match and change_match.group(1).lower() not in section_zero.lower():
                failures.append(
                    f"FAIL: C9 step 4.{number} cites change "
                    f"{change_match.group(1)!r}, which does not appear "
                    "in §0 (the active-change link)"
                )
            if not task_match or not task_match.group(1).strip():
                failures.append(
                    f"FAIL: C9 step 4.{number} cites an empty task"
                )

    # C10: §0 carries the first-contact record: a `First contact:` line
    # with a date and the definition version, and the four detections
    # (stack, work-definition system, team evaluated, workflow) marked.
    section_zero_lines = by_number.get(0, [])
    first_contact = next(
        (line for line in section_zero_lines if FIRST_CONTACT_RE.search(line)),
        None,
    )
    missing_record = []
    if first_contact is None:
        missing_record.append("no `First contact:` line")
    else:
        if not DATE_RE.search(first_contact):
            missing_record.append("no date (YYYY-MM-DD) on the "
                                  "`First contact:` line")
        if not DEFINITION_VERSION_RE.search(first_contact):
            missing_record.append("no definition version (vNN) on the "
                                  "`First contact:` line")
    for detection in FIRST_CONTACT_DETECTIONS:
        if not any(
            CHECKED_RE.search(line) and detection in line.lower()
            for line in section_zero_lines
        ):
            missing_record.append(f"no marked `[x]` {detection} detection")
    # Workflow detection, honestly by state: `[x]` only when agreed;
    # `[ ]` with an explicit proposal/none state is a complete honest
    # record; `[x]` over a proposal/none state is a false tick. A
    # placeholder line records nothing.
    workflow_lines = [
        line for line in section_zero_lines
        if "workflow" in line.lower()
        and (CHECKED_RE.search(line) or UNCHECKED_RE.search(line))
        and "<" not in line
    ]
    false_tick = any(
        CHECKED_RE.search(line) and WORKFLOW_INTERMEDIATE_RE.search(line)
        for line in workflow_lines
    )
    workflow_recorded = any(
        (CHECKED_RE.search(line)
         and not WORKFLOW_INTERMEDIATE_RE.search(line))
        or (UNCHECKED_RE.search(line)
            and WORKFLOW_INTERMEDIATE_RE.search(line))
        for line in workflow_lines
    )
    if false_tick:
        missing_record.append(
            "workflow detection marked `[x]` over a proposal/none "
            "state — a false tick; the honest intermediate state "
            "stays `[ ]` until the workflow is agreed"
        )
    elif not workflow_recorded:
        missing_record.append(
            "no workflow detection recorded by state (`[x]` when "
            "agreed, or `[ ]` with proposal (pending "
            "validation/approval) / none)"
        )
    if missing_record:
        failures.append(
            "FAIL: C10 §0 first-contact record is incomplete: "
            + "; ".join(missing_record)
        )

    # C11/C12: §10 carries the task-state record. State changes are
    # appended as new lines, so the LAST `Task state:` line is the
    # current one; it must name a valid state and carry its date.
    task_state_lines = [
        line for line in by_number.get(10, [])
        if "task state:" in line.lower()
    ]
    if not task_state_lines:
        failures.append(
            "FAIL: C11 §10 carries no `Task state:` line (expected the "
            "current state: pending, in progress, blocked or done)"
        )
    else:
        current_state_line = task_state_lines[-1]
        state_match = TASK_STATE_RE.search(current_state_line)
        state = ""
        if state_match:
            state = " ".join(state_match.group(1).split()).lower()
        if state not in TASK_STATES:
            failures.append(
                f"FAIL: C11 §10 latest task state is {state!r}, expected "
                "one of: pending, in progress, blocked, done"
            )
        if not UPDATED_DATE_RE.search(current_state_line):
            failures.append(
                "FAIL: C12 §10 latest `Task state:` line carries no "
                "`updated:` date (YYYY-MM-DD)"
            )

    if failures:
        print("\n".join(failures))
        return 1
    print(
        f"OK: plan is self-conformant in {plan_file} "
        f"({len(sections)} sections, {len(steps)} §4 steps, "
        f"{len(criteria)} §5 criteria checked)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
