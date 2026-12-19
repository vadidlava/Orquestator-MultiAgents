#!/usr/bin/env python3
"""Validate a plan archive manifest against the archive file.

Usage:
    python3 check-plan-archive.py <manifest-file>
        [--archive <archive-file>] [--plan <thinned-plan-file>]

The manifest format is defined in assets/manifest-template.md. Checks:
  (a) The manifest declares the plan, the archive file and the index
      pointer (archive path + first block anchor).
  (b) The user's approval is recorded: `Approved by user: yes` with a
      date (YYYY-MM-DD) and the approval quoted verbatim. Anything else
      ("no", "pending", missing) fails — nothing moves unapproved.
  (c) At least one block is declared; each block carries a source range,
      a unique anchor and a sha256 (64 lowercase hex digits).
  (d) Every declared block exists in the archive between its anchor
      markers (<!-- archive-block: <anchor> --> ... <!-- /archive-block:
      <anchor> -->), is non-empty, and its sha256 matches the verbatim
      block text: the block's lines joined with "\\n" plus one trailing
      "\\n", encoded UTF-8. A declared line count must match too.
  (e) With --plan, the index pointer and every block pointer
      (<archive>#<anchor>) appear in the thinned plan draft.

The archive path comes from --archive, else from the manifest's
`Archive:` line, resolved from the working directory first, then
relative to the manifest's folder, then its parent folder.

Exit 0 prints what was verified. Any failure exits 1 and lists each
failure. Only the Python standard library is used; runs on macOS,
Linux, Windows.
"""

import argparse
import hashlib
import re
import sys
from pathlib import Path

FIELD_RE = {
    "plan": re.compile(r"^-\s*Plan:\s*(\S+)", re.IGNORECASE),
    "archive": re.compile(r"^-\s*Archive:\s*(\S+)", re.IGNORECASE),
    "approved": re.compile(r"^-\s*Approved by user:\s*(.*)$", re.IGNORECASE),
    "index": re.compile(r"^-\s*Index pointer:\s*(\S+)", re.IGNORECASE),
}
BLOCK_HEADING_RE = re.compile(r"^###\s+Block\s+\d+\b")
BLOCK_FIELD_RE = {
    "source": re.compile(r"^-\s*Source:\s*(.+)$", re.IGNORECASE),
    "lines": re.compile(r"^-\s*Lines:\s*(\d+)\s*$", re.IGNORECASE),
    "anchor": re.compile(r"^-\s*Anchor:\s*(\S+)", re.IGNORECASE),
    "sha256": re.compile(r"^-\s*sha256:\s*([0-9a-fA-F]{64})\s*$", re.IGNORECASE),
}
APPROVAL_RE = re.compile(
    r"^yes\b.*\b\d{4}-\d{2}-\d{2}\b.*\"[^\"]+\"", re.IGNORECASE
)
DATE_RE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")


def parse_manifest(lines):
    """Return (fields, blocks); blocks are dicts of their declared fields."""
    fields = {}
    blocks = []
    current = None
    for line in lines:
        if BLOCK_HEADING_RE.match(line):
            current = {"heading": line.strip()}
            blocks.append(current)
            continue
        if line.startswith("## "):
            current = None
            continue
        if current is not None:
            for name, pattern in BLOCK_FIELD_RE.items():
                match = pattern.match(line)
                if match and name not in current:
                    current[name] = match.group(1).strip().strip("`")
            continue
        for name, pattern in FIELD_RE.items():
            match = pattern.match(line)
            if match and name not in fields:
                fields[name] = match.group(1).strip().strip("`")
    return fields, blocks


def resolve_archive(declared, manifest_path, override):
    """Resolve the archive file: override, then cwd, manifest dir, parent."""
    if override is not None:
        return override
    declared_path = Path(declared)
    candidates = [
        declared_path,
        manifest_path.resolve().parent / declared_path,
        manifest_path.resolve().parent.parent / declared_path,
    ]
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    return candidates[0]


def archive_block_lines(archive_lines, anchor):
    """Verbatim lines between the anchor markers, or None if absent."""
    start_marker = f"<!-- archive-block: {anchor} -->"
    end_marker = f"<!-- /archive-block: {anchor} -->"
    try:
        start = archive_lines.index(start_marker)
        end = archive_lines.index(end_marker, start + 1)
    except ValueError:
        return None
    return archive_lines[start + 1:end]


def block_sha256(block_lines):
    """sha256 of the verbatim block text: lines + trailing newline, UTF-8."""
    text = "\n".join(block_lines) + "\n"
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def main(argv):
    parser = argparse.ArgumentParser(prog="check-plan-archive.py")
    parser.add_argument("manifest_file", type=Path)
    parser.add_argument("--archive", type=Path, default=None)
    parser.add_argument("--plan", type=Path, default=None)
    args = parser.parse_args(argv)

    if not args.manifest_file.is_file():
        print(f"FAIL: manifest file not found: {args.manifest_file}")
        return 1
    try:
        manifest_lines = args.manifest_file.read_text(
            encoding="utf-8", errors="replace"
        ).splitlines()
    except OSError as exc:
        print(f"FAIL: cannot read manifest {args.manifest_file}: {exc}")
        return 1

    fields, blocks = parse_manifest(manifest_lines)
    failures = []

    # (a) Declared plan, archive, index pointer.
    for name in ("plan", "archive", "index"):
        if name not in fields:
            label = {"plan": "Plan", "archive": "Archive",
                     "index": "Index pointer"}[name]
            failures.append(
                f"FAIL: manifest declares no `{label}:` line"
            )
    archive_declared = fields.get("archive", "")
    index_pointer = fields.get("index", "")
    if archive_declared and index_pointer:
        if not index_pointer.startswith(archive_declared + "#"):
            failures.append(
                "FAIL: index pointer "
                f"{index_pointer!r} does not point into the declared "
                f"archive {archive_declared!r} (expected "
                f"{archive_declared}#<anchor>)"
            )

    # (b) Recorded user approval: yes + date + verbatim quote.
    approval = fields.get("approved")
    if approval is None:
        failures.append(
            "FAIL: manifest records no `Approved by user:` line — "
            "nothing moves without the user's approval"
        )
    elif not APPROVAL_RE.search(approval):
        failures.append(
            "FAIL: manifest is not approved by the user "
            f"({approval!r}); expected `Approved by user: yes — "
            "YYYY-MM-DD — \"<verbatim approval>\"`"
        )

    # (c) Blocks declared, each complete, anchors unique.
    if not blocks:
        failures.append("FAIL: manifest declares no blocks to archive")
    anchors = []
    for block in blocks:
        label = block["heading"]
        for name in ("source", "anchor", "sha256"):
            if name not in block:
                failures.append(
                    f"FAIL: {label} declares no `{name}:` field"
                )
        if "anchor" in block:
            anchors.append(block["anchor"])
    if len(anchors) != len(set(anchors)):
        failures.append("FAIL: manifest repeats a block anchor")
    if index_pointer and "#" in index_pointer and anchors:
        index_anchor = index_pointer.split("#", 1)[1]
        if index_anchor not in anchors:
            failures.append(
                f"FAIL: index pointer anchor {index_anchor!r} is not one "
                "of the declared block anchors"
            )

    # (d) Each block verbatim in the archive, hash matching.
    archive_path = None
    if archive_declared or args.archive is not None:
        archive_path = resolve_archive(
            archive_declared, args.manifest_file, args.archive
        )
        if not archive_path.is_file():
            failures.append(
                f"FAIL: archive file not found: {archive_path}"
            )
            archive_path = None
    if archive_path is not None:
        try:
            archive_lines = archive_path.read_text(
                encoding="utf-8", errors="replace"
            ).splitlines()
        except OSError as exc:
            print(f"FAIL: cannot read archive {archive_path}: {exc}")
            return 1
        for block in blocks:
            anchor = block.get("anchor")
            if not anchor:
                continue
            block_lines = archive_block_lines(archive_lines, anchor)
            if block_lines is None:
                failures.append(
                    f"FAIL: block {anchor!r} not found in {archive_path} "
                    "between its archive-block markers"
                )
                continue
            if not any(line.strip() for line in block_lines):
                failures.append(
                    f"FAIL: block {anchor!r} in {archive_path} is empty"
                )
                continue
            if "lines" in block and int(block["lines"]) != len(block_lines):
                failures.append(
                    f"FAIL: block {anchor!r} declares {block['lines']} "
                    f"lines but the archive block holds "
                    f"{len(block_lines)}"
                )
            declared_hash = block.get("sha256", "").lower()
            actual_hash = block_sha256(block_lines)
            if declared_hash and declared_hash != actual_hash:
                failures.append(
                    f"FAIL: block {anchor!r} sha256 mismatch: manifest "
                    f"declares {declared_hash}, the verbatim block in "
                    f"{archive_path} hashes to {actual_hash}"
                )

    # (e) Index pointers present in the thinned draft.
    if args.plan is not None:
        if not args.plan.is_file():
            failures.append(f"FAIL: plan file not found: {args.plan}")
        else:
            plan_text = args.plan.read_text(
                encoding="utf-8", errors="replace"
            )
            pointers = [index_pointer] if index_pointer else []
            pointers += [
                f"{archive_declared}#{anchor}" for anchor in anchors
            ]
            for pointer in dict.fromkeys(pointers):
                if pointer and pointer not in plan_text:
                    failures.append(
                        f"FAIL: index pointer {pointer!r} does not "
                        f"appear in the thinned plan {args.plan}"
                    )

    if failures:
        print("\n".join(failures))
        return 1
    verified = (
        f"manifest approved, {len(blocks)} block(s) hash-verified "
        f"verbatim in {archive_path}, index pointer declared"
    )
    if args.plan is not None:
        verified += f" and present in {args.plan}"
    print(f"OK: {verified}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
