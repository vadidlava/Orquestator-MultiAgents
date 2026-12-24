# <role> approval, revision <N>

- Harness: <codex | opencode | claude-code>
- User approval: <YYYY-MM-DD> — <message reference or excerpt approving this revision>

## Project need and workflow stages

<Why this role is needed and where the workflow calls it.>

## Name

<Kebab-case role name, matching the agent file's stem.>

## Description

<Precise third-person description of the role and when to invoke it.>

## Instructions

<Role, inputs, outputs, and limits, including scope and escalation. Keep
project specifics in the per-project file.>

## Least-privilege permissions

<Allowed tools, commands, and write scope. For each restriction, record
its source: harness-enforced, prompt-instructed, inherited-from-parent,
or a combination. Include the approval requirement for worktree cleanup
for an integrator.>

## Step limit

<Maximum steps per invocation as a number. Record whether the harness
enforces it or the role follows it as an instruction.>

## Approved harness definition

````
<Complete active agent file in its native harness format, ending with a newline.>
````
