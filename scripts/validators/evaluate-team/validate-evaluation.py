#!/usr/bin/env python3
"""Validate a PLAN.md section 9 evaluation record.

Usage:
    python3 validate-evaluation.py <PLAN.md>

Checks:
  (a) A section 9 exists.
  (b) At least one verdict line is present in it: a line naming an agent
      with a verdict word (keep / improve / delete / create) and a reason.
  (c) The team for the task is assigned in it.
  (d) The trigger for the next evaluation is set in it.
  (e) A sequence entry is present in it: a line stating whether the
      complete panorama existed and the deviation-stopping workflow
      gates were defined by the architect(s) before any code was
      delegated — or that implementation started without them (a
      recorded failure).
  (f) Section 9 records the periodic trigger as a count: a number of
      delegated tasks after which the next periodic evaluation runs.
      Section 9 is append-only, so when several trigger lines exist the
      LAST one is the current trigger.
  (g) Section 10 records the running delegation count: delegations
      since the last periodic evaluation. Section 10 is append-only,
      so when several count lines exist the LAST one is the current
      count; earlier lines are history, never the running count.
  (h) The evaluation is not due: when the running count in section 10
      has reached the trigger recorded in section 9, the periodic
      evaluation must run before the next delegation. The count resets
      to 0 when a periodic evaluation is recorded, so a count at or
      above the trigger means no evaluation has run since.
  (i) The consistency matrix is present in section 9 (mandatory at
      first contact and at every periodic evaluation): a markdown
      table with the exact header columns Agent | Use points |
      Effective tools | Restriction source | Writes | Workflow
      stages, one row per evaluated agent, no empty cells, and a
      Restriction source made only of harness-enforced /
      prompt-instructed / inherited-from-parent tokens joined by '+'.
      A row is required for every agent with a verdict (unless its
      last verdict is delete) and for every agent named in the team
      or as a workflow stage owner. Section 9 is append-only: the
      LAST matrix is the current one.
  (j) Every agent named in the team or as a workflow stage owner has
      a verdict line.
  (k) Every improve verdict declares its disposition in section 9:
      applied, or deferred with a reason and a trigger.
  (l) Every agent in the matrix has a use-points coverage line
      ('- Use points (<agent>): <point>: covered; <point>: improve
      — <reason>') with every listed point marked covered or improve.
  (m) A trigger-event record is present: '- Trigger event:
      <first-contact|periodic-count|major-phase-close|
      repeated-failure|stack-or-conventions-change> — evidence:
      <...> — date: YYYY-MM-DD'. The LAST such line is the current
      evaluation's event.

Any failure exits 1 and lists what is missing: a mechanical failure
stops the flow before delegating. The validator checks the form and
consistency of the record only; whether a verdict is justified, the
matrix cells are true, or the team is the right team is semantic
judgement and stays human.
Only the Python standard library is used; runs on macOS, Linux, Windows.
"""

import re
import sys
from datetime import date
from pathlib import Path

SECTION9_RE = re.compile(r"^#{1,3}\s*9[\.\)\s]")
SECTION10_RE = re.compile(r"^#{1,3}\s*10[\.\)\s]")
# The block ends at the next level-1 or level-2 heading only: level-3
# subheadings (###) inside section 9 are part of the section, not its end.
# (An earlier version cut at any heading and gave a false negative on a
# section 9 structured with ### subsections.)
HEADING_RE = re.compile(r"^#{1,2}\s+")
# Periodic trigger count in section 9: "trigger ... <n> delegated tasks".
TRIGGER_COUNT_RE = re.compile(
    r"trigger\b[^0-9\r\n]{0,80}?(\d+)\s+delegated tasks?",
    re.IGNORECASE,
)
# Running delegation count in section 10:
# "Delegations since last periodic evaluation: <n> / trigger <n>".
COUNT_RE = re.compile(
    r"delegations since last periodic evaluation\s*:\s*(\d+)",
    re.IGNORECASE,
)

VERDICT_WORDS = (
    "keep", "improve", "delete", "create",
)
VERDICT_RE = re.compile(
    r"^\s*[-*]?\s*([A-Za-z][\w-]*)\s*[:\-–—]\s+.*\b("
    + "|".join(VERDICT_WORDS)
    + r")\b(.*)$",
    re.IGNORECASE,
)
TEAM_RE = re.compile(r"\b(team)\b.*\b(task|assign)", re.IGNORECASE)
TEAM_RE_ALT = re.compile(r"\b(assign).*\b(team)\b", re.IGNORECASE)
TRIGGER_RE = re.compile(
    r"\b(next evaluation|next trigger)\b",
    re.IGNORECASE,
)
# Sequence entry: one line in section 9 that declares whether the complete
# panorama existed and the deviation-stopping workflow gates were defined
# by the architect(s) before any code was delegated — or that implementation
# started without them. It must name the panorama AND the gates, plus a
# timing/declaration marker, so a bare mention of either word does not pass.
SEQUENCE_MARKER_RE = re.compile(
    r"\b(before|without|exist|defined)\b",
    re.IGNORECASE,
)

# --- consistency record (checks i-m) -------------------------------------
MATRIX_HEADER = ["agent", "use points", "effective tools",
                 "restriction source", "writes", "workflow stages"]
RESTRICTION_SOURCES = {"harness-enforced", "prompt-instructed",
                       "inherited-from-parent"}
TRIGGER_EVENT_TYPES = {"first-contact", "periodic-count",
                       "major-phase-close", "repeated-failure",
                       "stack-or-conventions-change"}
# '- Team for this task: coder; tester; reviewer (assigned in this order)'
TEAM_LINE_RE = re.compile(r"^\s*[-*]\s*team\b[^:]*:\s*(.+)$", re.IGNORECASE)
# '- Workflow stage owners: implementation: coder; verification: tester'
STAGE_OWNERS_RE = re.compile(
    r"^\s*[-*]\s*workflow stage owners\s*:\s*(.+)$", re.IGNORECASE)
# '- Use points (coder): implementation: covered; unit tests: improve — why'
USE_POINTS_RE = re.compile(
    r"^\s*[-*]\s*use points\s*\(([\w-]+)\)\s*:\s*(.+)$", re.IGNORECASE)
USE_POINT_MARK_RE = re.compile(r":\s*(covered|improve)\b", re.IGNORECASE)
# '- Improve disposition: tester — deferred — reason: ... — trigger: ...'
# '- Improve disposition: tester — applied (description rewritten)'
DISPOSITION_RE = re.compile(
    r"^\s*[-*]\s*improve disposition\s*:\s*([\w-]+)\b(.*)$", re.IGNORECASE)
# '- Trigger event: first-contact — evidence: ... — date: YYYY-MM-DD'
TRIGGER_EVENT_RE = re.compile(
    r"^\s*[-*]\s*trigger event\s*:\s*([\w-]+)\b(.*)$", re.IGNORECASE)
AGENT_TOKEN_RE = re.compile(r"[A-Za-z][\w-]*")
TEAM_STOPWORDS = {"assigned", "in", "this", "order", "and", "the", "for",
                  "task", "team"}


def has_sequence_entry(block):
    for line in block:
        low = line.lower()
        if "panorama" in low and "gate" in low \
                and SEQUENCE_MARKER_RE.search(line):
            return True
    return False


def section9_block(lines):
    """Return the lines of section 9, or None if there is no section 9."""
    start = None
    for i, line in enumerate(lines):
        if SECTION9_RE.match(line):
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


def section_block(lines, section_re):
    """Return the lines of a numbered section, or None if it is missing."""
    start = None
    for i, line in enumerate(lines):
        if section_re.match(line):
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


def table_cells(line):
    """Cells of a markdown table row, or None if the line is not a row."""
    stripped = line.strip()
    if not stripped.startswith("|"):
        return None
    return [cell.strip() for cell in stripped.strip("|").split("|")]


def last_matrix_rows(block):
    """Rows of the LAST consistency matrix in section 9, or None.

    The matrix is the table whose header is exactly MATRIX_HEADER,
    followed by a separator row; data rows follow until the table ends.
    Section 9 is append-only, so a later evaluation's matrix supersedes
    an earlier one, like the trigger and count lines.
    """
    rows = None
    i = 0
    while i < len(block):
        cells = table_cells(block[i])
        if cells is not None and [c.lower() for c in cells] == MATRIX_HEADER:
            data = []
            j = i + 1
            if j < len(block):
                sep = table_cells(block[j])
                if sep is not None and all(
                        re.fullmatch(r":?-{3,}:?", c) for c in sep):
                    j += 1
            while j < len(block):
                row = table_cells(block[j])
                if row is None:
                    break
                data.append(row)
                j += 1
            rows = data
            i = j
        else:
            i += 1
    return rows


def team_agents(block):
    """Agents named in the LAST team line of section 9 (append-only)."""
    agents = []
    for line in block:
        match = TEAM_LINE_RE.match(line)
        if not match:
            continue
        content = match.group(1).split("(")[0]
        agents = []
        for chunk in re.split(r"[;,]", content):
            token = AGENT_TOKEN_RE.search(chunk)
            if token and token.group(0).lower() not in TEAM_STOPWORDS:
                agents.append(token.group(0).lower())
    return agents


def stage_owner_agents(block):
    """Agents named in the LAST workflow-stage-owners line (append-only)."""
    agents = []
    for line in block:
        match = STAGE_OWNERS_RE.match(line)
        if not match:
            continue
        agents = []
        for pair in match.group(1).split(";"):
            if ":" not in pair:
                continue
            token = AGENT_TOKEN_RE.search(pair.rsplit(":", 1)[1])
            if token:
                agents.append(token.group(0).lower())
    return agents


def check_consistency(block, verdict_by_agent):
    """Checks (i)-(m): matrix, verdicts, dispositions, coverage, event."""
    failures = []
    team = team_agents(block)
    owners = stage_owner_agents(block)
    named = sorted(set(team) | set(owners))

    # (i) Consistency matrix: present, no empty cells, valid restriction
    # source, a row for every agent that must be in it.
    rows = last_matrix_rows(block)
    matrix_agents = []
    if rows is None:
        failures.append(
            "FAIL: no consistency matrix in section 9 (need a markdown "
            "table with header '| Agent | Use points | Effective tools "
            "| Restriction source | Writes | Workflow stages |', one "
            "row per evaluated agent; mandatory at first contact and "
            "at every periodic evaluation)"
        )
    else:
        problems = []
        for row in rows:
            if len(row) != len(MATRIX_HEADER) or any(not c for c in row):
                problems.append(
                    f"row {row[0] if row else '?'} has an empty cell "
                    "or the wrong number of cells")
                if row and row[0]:
                    matrix_agents.append(row[0].lower())
                continue
            agent = row[0].lower()
            matrix_agents.append(agent)
            sources = [s.strip().lower() for s in row[3].split("+")]
            if not sources or any(s not in RESTRICTION_SOURCES
                                  for s in sources):
                problems.append(
                    f"row {agent}: restriction source {row[3]!r} is not "
                    "harness-enforced, prompt-instructed or "
                    "inherited-from-parent (joined by '+' when combined)")
        required = {a for a, v in verdict_by_agent.items() if v != "delete"}
        required |= set(named)
        missing = sorted(required - set(matrix_agents))
        if missing:
            problems.append(
                "no matrix row for: " + ", ".join(missing))
        if problems:
            failures.append(
                "FAIL: consistency matrix in section 9 is incomplete: "
                + "; ".join(problems))

    # (j) Every team / stage-owner agent has a verdict.
    no_verdict = [a for a in named if a not in verdict_by_agent]
    if no_verdict:
        failures.append(
            "FAIL: agent(s) named in the team or as workflow stage "
            "owners with no verdict in section 9: "
            + ", ".join(no_verdict))

    # (k) Every improve verdict declares applied or deferred+reason+trigger.
    dispositions = {}
    for line in block:
        match = DISPOSITION_RE.match(line)
        if match:
            dispositions[match.group(1).lower()] = match.group(2)
    undisposed = []
    for agent, verdict in sorted(verdict_by_agent.items()):
        if verdict != "improve":
            continue
        rest = dispositions.get(agent, "")
        low = rest.lower()
        if re.search(r"\bapplied\b", low):
            continue
        reason = re.search(r"\breason\s*:\s*(.+?)(?:—|--| - )\s*trigger\s*:",
                           rest, re.IGNORECASE)
        trigger = re.search(r"\btrigger\s*:\s*(\S.*)$", rest, re.IGNORECASE)
        if "deferred" in low and reason and reason.group(1).strip(" —-") \
                and trigger and trigger.group(1).strip():
            continue
        undisposed.append(agent)
    if undisposed:
        failures.append(
            "FAIL: improve verdict(s) with no disposition in section 9 "
            "(need '- Improve disposition: <agent> — applied' or "
            "'- Improve disposition: <agent> — deferred — reason: ... "
            "— trigger: ...') for: " + ", ".join(undisposed))

    # (l) Every matrix agent has a use-points line, each point marked.
    coverage = {}
    for line in block:
        match = USE_POINTS_RE.match(line)
        if match:
            coverage[match.group(1).lower()] = match.group(2)
    problems = []
    for agent in matrix_agents:
        content = coverage.get(agent)
        if content is None:
            problems.append(f"no use-points line for {agent}")
            continue
        for entry in content.split(";"):
            if entry.strip() and not USE_POINT_MARK_RE.search(entry):
                problems.append(
                    f"use point of {agent} not marked covered/improve: "
                    f"{entry.strip()!r}")
    if problems:
        failures.append(
            "FAIL: use-points coverage in section 9 is incomplete "
            "(need '- Use points (<agent>): <point>: covered; "
            "<point>: improve — <reason>' per matrix agent): "
            + "; ".join(problems))

    # (m) Trigger-event record: type, evidence and date. Last line wins.
    events = [m for m in (TRIGGER_EVENT_RE.match(line) for line in block) if m]
    if not events:
        failures.append(
            "FAIL: no trigger-event record in section 9 (need "
            "'- Trigger event: <first-contact|periodic-count|"
            "major-phase-close|repeated-failure|"
            "stack-or-conventions-change> — evidence: <...> — date: "
            "YYYY-MM-DD')")
    else:
        kind, rest = events[-1].group(1).lower(), events[-1].group(2)
        evidence = re.search(
            r"\bevidence\s*:\s*(.+?)(?:—|--| - )\s*date\s*:", rest,
            re.IGNORECASE)
        day = re.search(r"\bdate\s*:\s*(\d{4})-(\d{2})-(\d{2})\b", rest,
                        re.IGNORECASE)
        valid_date = False
        if day:
            try:
                date(int(day.group(1)), int(day.group(2)), int(day.group(3)))
                valid_date = True
            except ValueError:
                valid_date = False
        if kind not in TRIGGER_EVENT_TYPES or not evidence \
                or not evidence.group(1).strip(" —-") or not valid_date:
            failures.append(
                "FAIL: trigger-event record in section 9 is invalid "
                "(need a type of first-contact, periodic-count, "
                "major-phase-close, repeated-failure or "
                "stack-or-conventions-change, with evidence and a "
                "YYYY-MM-DD date)")
    return failures, len(matrix_agents)


def main(argv):
    if len(argv) != 2:
        print("usage: validate-evaluation.py <PLAN.md>")
        return 2
    plan_path = Path(argv[1])
    if not plan_path.is_file():
        print(f"FAIL: PLAN.md not found: {plan_path}")
        return 1
    lines = plan_path.read_text(encoding="utf-8", errors="replace").splitlines()
    failures = []

    block = section9_block(lines)
    if block is None:
        print("FAIL: section 9 is missing in PLAN.md")
        return 1

    verdicts = 0
    verdict_by_agent = {}
    for line in block:
        match = VERDICT_RE.match(line)
        if match and len(match.group(3).strip()) >= 10:
            verdicts += 1
            # Append-only: the last verdict per agent is the current one.
            verdict_by_agent[match.group(1).lower()] = \
                match.group(2).lower()
    if verdicts == 0:
        failures.append(
            "FAIL: no verdict line in section 9 "
            "(need a line naming an agent with a verdict "
            "keep/improve/delete/create and a reason)"
        )

    block_text = "\n".join(block)
    if not (TEAM_RE.search(block_text) or TEAM_RE_ALT.search(block_text)):
        failures.append("FAIL: no team assigned for this task in section 9")
    if not TRIGGER_RE.search(block_text):
        failures.append(
            "FAIL: no trigger for the next evaluation in section 9"
        )
    if not has_sequence_entry(block):
        failures.append(
            "FAIL: no panorama/gates sequence entry in section 9 "
            "(need a line stating whether the complete panorama existed "
            "and the deviation-stopping workflow gates were defined by "
            "the architect(s) before delegating code)"
        )

    # (f) Section 9 records the periodic trigger as a count of delegated
    # tasks. Append-only: the LAST trigger line is the current one. The
    # trigger-event and improve-disposition lines also mention a trigger;
    # they are not the periodic count and never supersede it.
    trigger_count = None
    trigger_lines = [
        line for line in block
        if not TRIGGER_EVENT_RE.match(line)
        and not DISPOSITION_RE.match(line)
    ]
    trigger_matches = TRIGGER_COUNT_RE.findall("\n".join(trigger_lines))
    if not trigger_matches:
        failures.append(
            "FAIL: no periodic trigger count in section 9 "
            "(need a line recording the trigger as a number of delegated "
            "tasks, e.g. 'Next trigger: periodic evaluation after "
            "<n> delegated tasks')"
        )
    else:
        trigger_count = int(trigger_matches[-1])

    # (g) Section 10 records the running delegation count. Append-only:
    # the LAST count line is the current count, earlier ones are history.
    block10 = section_block(lines, SECTION10_RE)
    delegation_count = None
    if block10 is None:
        failures.append("FAIL: section 10 is missing in PLAN.md "
                        "(need the running delegation count there)")
    else:
        count_matches = COUNT_RE.findall("\n".join(block10))
        if not count_matches:
            failures.append(
                "FAIL: no running delegation count in section 10 "
                "(need a line 'Delegations since last periodic "
                "evaluation: <n> / trigger <n>')"
            )
        else:
            delegation_count = int(count_matches[-1])

    # (h) The evaluation is not due: the count must be below the trigger.
    if trigger_count is not None and delegation_count is not None:
        if delegation_count >= trigger_count:
            failures.append(
                f"FAIL: periodic evaluation is due: {delegation_count} "
                f"delegations since the last evaluation, trigger is "
                f"{trigger_count} — run the periodic evaluation before "
                "the next delegation"
            )

    # (i)-(m) Consistency of the record: matrix, verdicts for named
    # agents, improve dispositions, use-points coverage, trigger event.
    consistency_failures, matrix_rows = check_consistency(
        block, verdict_by_agent)
    failures.extend(consistency_failures)

    if failures:
        print("\n".join(failures))
        return 1
    print(f"OK: section 9 present, {verdicts} verdict line(s), "
          "team assigned, next trigger set, sequence entry present, "
          f"periodic trigger {trigger_count} delegated tasks, "
          f"{delegation_count} delegations since last evaluation "
          "(latest count line in section 10), "
          f"consistency matrix with {matrix_rows} row(s), "
          "use-points coverage, improve dispositions and "
          "trigger event recorded")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
