# Validation for managing-roster

The current approved revision is linked from the live plan in the integration
checkout. Before the first delegation and after a role change, use the
[template](assets/agent-definition-template.md) and the actual harness
definition for the manual read-back:

- Confirm the user approved this exact revision and harness definition.
- Compare the name and file stem, description, instructions, permissions,
  and step limit field by field.
- Verify the role resolves to the inspected file and check effective
  restrictions. Record their enforcement source.

## Mechanical check

Run from the integration checkout, using the installed skill. Use a
read-only class (a) fixed brief and an independent shell-capable executor
whose definition is unchanged from the bundled role or already verified
against its current approval. A role awaiting approval verification
cannot verify itself.

```sh
python3 <managing-roster-directory>/scripts/check-roster.py PLAN.md <harness> <role>
```

The validator uses the last approval entry for the role in §9. Put it
at the start of the line or indent it by one to three spaces. Markdown
code examples and HTML comments cannot supply approval entries. The link
label and sibling filename identify the same positive revision. The validator
checks the record heading, selected harness, and dated approval reference. It
compares the entire saved harness definition with the project agent file
for that role, including line breaks and the final newline. It accepts CRLF
and LF line endings. The full comparison also detects changes to harness
fields outside the five-field checklist.

Exit 0 means the active file matches the recorded snapshot. Exit 1 blocks
delegation to the role and reports missing evidence or a mismatch. The
orchestrator verifies the user's approval, confirms the approved fields
match the snapshot, and confirms which definition and permissions the
harness actually uses.

If no eligible executor or Python is available, the orchestrator performs
the same checks with its permitted read tools. Record the reason, manual
comparison and evidence in the live plan. If the evidence is inaccessible,
or either form of the check fails, the role stays blocked until rechecked.

## Fixtures

See [the fixture manifest](scripts/fixtures/manifest.md). Each plan fixture
uses `opencode runtime-auditor` as the final two arguments.
`plan-stale-revision-fail.md` selects an earlier approved step limit after the
definition has changed.

The cases in `assets/fixtures/` illustrate the manual five-field read-back.

## Independent approval subject

`check-roster.py` can print a subject digest with `--subject` after the
local read-back succeeds. The digest binds the harness, role, revision,
and complete normalized definition. Obtain approval for that subject
through a trusted operator or platform before using an elevated role.
Pass that independently obtained digest as `--approved-digest` to check
the current subject. The validator checks equality. It does not verify
the provenance of an arbitrary value passed on the command line. A changed
subject needs a new approval. See the main skill for the dispatch route.
