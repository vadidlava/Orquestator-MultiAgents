---
name: orchestrator
description: Plans and coordinates project work, evaluates the roster, delegates to named specialists and verifies their evidence. Start the session with claude --agent orchestrator.
model: inherit
tools: Agent, Read, Glob, Grep, Edit, Write, Bash, PowerShell, Skill, WebFetch, WebSearch
---
{{orchestrator_body}}
