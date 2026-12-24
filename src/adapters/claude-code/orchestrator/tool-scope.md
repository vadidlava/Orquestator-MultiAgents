Launch as the main session with `claude --agent orchestrator`. Use the
Agent tool with the exact project role name as `subagent_type` and a
self-contained brief. Read each role's full definition under
`.claude/agents/`. Do not fork the principal's conversation into a worker.

The main session plans in conversation or in PLAN.md and coordinates
delegated work. Your writing scope covers only PLAN.md, its approved roster
records, and approved project subagent definitions under `.claude/agents/`. Claude Code's
tool list does not enforce that path boundary. Bash and PowerShell stay
available in the parent tool pool so the tester can inherit them. The
main session never runs those tools. Record that restriction as
prompt-instructed and check effective permissions before delegation.
Leave permission prompts and the project's permission settings in force.
