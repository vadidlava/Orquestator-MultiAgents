# Plan archive manifest — <YYYY-MM-DD>

<!--
  Exact format. check-plan-archive.py and the verify-report skill's
  plan-guard --archive-manifest parse these lines; keep the field labels
  and block headings as written here. Angle-bracket text is placeholder:
  replace every one of them.

  Rules:
  - Nothing moves before the user approves this manifest. The approval is
    recorded below, verbatim, with its date; "no" or "pending" means the
    archive run must not happen and both validators fail.
  - Archive is the single cumulative history file registered in PLAN.md
    §0 (docs/PLAN-ARCHIVE.md unless the project records another path).
    It is append-only: blocks are appended, existing content never edited.
  - Each block is a set of whole PLAN.md rows moved verbatim. In the
    archive each block is wrapped in anchor markers, exactly:

      ## Archived <YYYY-MM-DD> — Block <n> — <what it is>
      <!-- archive-block: <anchor> -->
      <the verbatim rows, byte-identical to PLAN.md>
      <!-- /archive-block: <anchor> -->

  - sha256 is over the verbatim block text only (not the heading, not the
    markers): the block's lines joined with "\n" plus one trailing "\n",
    encoded UTF-8. Anchors are unique across the whole archive file;
    date-prefixed anchors (archive-<YYYY-MM-DD>-block-<n>) keep them so.
  - Index pointer names where the thinned PLAN.md's §10 index table
    points for this run: the archive path plus the first block's anchor.
    The index table itself carries one row per block (see below).
  - Paths are project-relative. Validators resolve the archive path from
    the working directory first (run them from the project root), then
    relative to the manifest's folder, then its parent folder.
  - Keep the approved manifest with the archive after the run; PLAN.md
    §10 records its path, the date, the ranges and the block hashes.
-->

- Plan: PLAN.md
- Archive: docs/PLAN-ARCHIVE.md
- Approved by user: yes — <YYYY-MM-DD> — "<the user's approval, verbatim>"
- Index pointer: docs/PLAN-ARCHIVE.md#archive-<YYYY-MM-DD>-block-1

## Blocks

### Block 1 — <what moves, e.g. superseded §10 state lines>

- Source: PLAN.md §<n> lines <first>-<last>
- Lines: <count of verbatim rows in the block>
- Anchor: archive-<YYYY-MM-DD>-block-1
- sha256: <64 lowercase hex digits, over the verbatim block text>

### Block 2 — <what moves, e.g. closed task rows>

- Source: PLAN.md §<n> lines <first>-<last>
- Lines: <count of verbatim rows in the block>
- Anchor: archive-<YYYY-MM-DD>-block-2
- sha256: <64 lowercase hex digits, over the verbatim block text>

<!--
  What the thinned PLAN.md draft must carry in §10 (index table, one row
  per block) and the append-only §10 entry the orchestrator adds when
  applying the verified draft:

  | Archived | Source | Pointer | sha256 |
  |---|---|---|---|
  | <YYYY-MM-DD> | §<n> lines <first>-<last> | docs/PLAN-ARCHIVE.md#archive-<YYYY-MM-DD>-block-1 | <hash> |

  - Plan archived <YYYY-MM-DD> under approved manifest <manifest path> —
    ranges: <§n lines first-last, ...> — sha256: <block hashes>
-->
