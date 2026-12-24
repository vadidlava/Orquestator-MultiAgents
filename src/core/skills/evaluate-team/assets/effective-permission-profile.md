# Effective permission profile

Record the effective profile before delegating work that requires a security boundary. Use the active harness version, project configuration, and execution identity in the record. Each check should name the harness control or external isolation that produced the result.

| Role | Files | Tools and data | Verification |
|---|---|---|---|
| Orchestrator | Read assigned project context. Limit writes to the live plan and approved governance files. | Delegate. Use web or connectors only for an approved task and destination. | Confirm path restrictions and which delegated tool capabilities remain available to the principal. |
| Coder | Read required context. Write the exact assigned files in the assigned checkout. | Keep shell, network, and connectors outside the default write assignment. Add a named capability only where required. | Check the intended file access and denial of unrelated writes. |
| Tester | Read the inputs. Write only expected outputs in task-scoped scratch under an explicit assignment. | Run approved checks in a confined environment without publication credentials or unrelated connectors. Restrict test egress to approved destinations. | Check exact executable and checkout, scratch scope, and whether shell, network and credentials are confined. |
| Reviewer, architect, technical lead, explorer | Read the assigned scope. | Read-only reasoning, with approved research access only when the brief needs it. | Verify the tools cannot edit, execute shell, delegate, or access unrelated connectors in the assigned environment. |
| Integrator | Read and operate only on assigned Git paths and refs. | Execute approved Git lifecycle actions. Require separately verified authorization for destructive steps. | Verify the target, clean/dirty state, and exact execution scope before mutation. |

Record the effective read/write roots, executable or command scope, network destinations, connector names and the role assignment being tested. Use benign files and synthetic data. Test one permitted operation and a denied operation for each required boundary. Keep a boundary marked prompt-instructed or unverified until a control or an observed result supports the claim.

- **Codex.** Workers share their parent's sandbox and approval policy. For enforced separation, launch the review or architecture task in a separate confined read-only session with only the necessary connector tools. Review effective settings in that session. [Codex subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents)
- **OpenCode.** The bundled role files use ordered permission rules. Keep the default deny before per-tool rules. Scope any extra reads or writes and have the tester run shell only within a separately verified boundary. Approval of one shell command does not by itself constrain subprocess paths or network access. [OpenCode permissions](https://opencode.ai/docs/permissions/)
- **Claude Code.** The installed roles constrain tool selection. Configure project or managed settings for path and command controls, and verify sandbox, egress and MCP permissions in the actual session. Keep existing project and managed policy settings in force. Use a separate restricted shell session for sensitive tests when the inherited configuration cannot ensure the boundary. [Claude Code permissions](https://code.claude.com/docs/en/permissions)

When a necessary boundary is missing, hold the affected operation and record the reason. Continue work that fits the permissions actually in effect.
