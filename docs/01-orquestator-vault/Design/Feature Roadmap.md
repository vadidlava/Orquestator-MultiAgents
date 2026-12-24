---
title: Feature Roadmap
date: 2026-12-22
status: proposed
tags:
  - orchestrator
  - roadmap
  - memory
  - learning
---

# Feature Roadmap

This roadmap records future features awaiting feasibility evidence. [[Architecture]] and [[Orchestrator Workflow]] describe the current product. The [[Audit Remediation Plan]] tracks corrections separately. Active implementation belongs in the repository plan after approval.

Before starting implementation of a feature, tag its verified Git baseline and record the tag and commit in the repository plan. See [[Decisions#Git tags before new features]].

| Feature | Status | Proposed evaluation order | Decision needed |
| --- | --- | --- | --- |
| Persistent memory | Feasibility pending | First | Does structured recall improve cross-session continuity enough to justify a memory component? |
| Evidence-driven self-learning | Feasibility pending | After the memory evaluation | Can approved changes learned from previous runs improve the outcome of new tasks? |

## Persistent memory

Retrieve approved project decisions, recurring failure lessons and verified conventions after a process restart or a new session. Keep source references, scope and time for each entry, with a way to supersede, expire or delete it. Start the evaluation with curated project records from the existing plan, handoff and vault workflow. That workflow provides the baseline and remains authoritative for current task state. See [[Orchestrator Workflow#Continuity and archiving]].

Evidence required before approval:

- A new session can retrieve the correct approved record after restart. The same project can find its approved records from an assigned worktree, within the applicable role scope.
- Superseded and deleted records are excluded. Conflicting records surface uncertainty. Records from unrelated projects, users or roles stay outside the search scope.
- Retrieved text enters the brief as sourced context. It cannot grant permissions or change the active plan or workflow. The feature supports inspection, correction and deletion, with a policy for retained and sensitive data.
- Compare the existing file-based workflow, a small Python standard-library baseline with local SQLite, and a separate Rust prototype using Rig. Feed each the same records and queries. Measure relevant and incorrect recall, restart behavior, setup effort, latency, token cost and exposure of sensitive data. Exercise Codex, OpenCode and Claude Code before claiming coverage for any of them.

## Evidence-driven self-learning

The first candidate is a feedback loop that turns verified outcomes from earlier tasks into a persistent, measurable change in behavior. For example, repeated verification failures could produce a proposed change to the order of checks for a project. Test that candidate, approve its scope and version, apply it to later sessions and retain the prior version for rollback. This proposal operates at the workflow level and keeps model weights fixed.

Evidence required before approval:

- Collect comparable signals such as acceptance results, repeated failures, retries and corrections. Each candidate links to the runs and observations that support it. Define comparison measures and success thresholds before the trial.
- Compare two runs of the evaluation suite with the same model, tools and memory access. Keep procedure fixed for the baseline and apply the candidate procedure for the comparison. Use held-out tasks from different sessions and repeat the comparison as needed to account for model variation. Report completion rate, repeated errors and cost, together with any regressions.
- Activate only a versioned change with documented review and evidence. Verify reproducibility across sessions and rollback to the previous behavior. Keep permission policy, role definitions and authoritative workflow approvals outside automatic updates. Follow the context and authorization boundaries in the [[Orchestrator Security Audit]].

## Rig feasibility

Rig is a Rust library. The current Orquestator distribution renders and installs definitions for three external harnesses through a standard-library Python toolchain. Assess Rig as an optional component with a narrow interface. Start with a local CLI prototype and assess MCP separately if access from each harness warrants it. Record the Rust build and distribution effort before selecting a component. [Rig installation](https://rig.rs/docs/installation)

| Capability | What Rig can contribute | What Orquestator must validate or build |
| --- | --- | --- |
| Durable memory and recall | Conversation-memory interfaces, history windows and compaction, embeddings, and semantic retrieval over a vector store. | A durable backend, a curated project-record schema, access control, provenance, invalidation and retention. Rig's in-memory conversation backend loses its contents on restart. |
| Learning and evaluation | Structured extraction can identify candidate lessons. Mock models and recording and replay can support tests of the component's own agent runs. | The experiment, quality signals, held-out tasks, candidate approval, deployment and rollback. Evidence from runs executed in the Codex, OpenCode and Claude Code harnesses requires compatible integration and separate verification. |
| Execution state | Durable runs can serialize and resume a run that Rig controls. | Project task state stays in the integration plan. Validate any handoff between Rig and the external harnesses. |

[Rig memory](https://rig.rs/docs/concepts/memory/) · [Vector stores and RAG](https://rig.rs/docs/concepts/rag) · [Rig testing](https://rig.rs/docs/concepts/testing/) · [Recording and replay](https://rig.rs/docs/concepts/recording) · [Durable runs](https://rig.rs/docs/concepts/runs)

**Next decision.** Use the same synthetic dataset to establish the file and SQLite baselines and compare a small Rig prototype. Record measured value, integration and distribution cost, security boundaries, and a recommendation for each feature. Promote an item to implementation only after the feasibility findings and the proposed scope are approved. The current review covered documentation, with no prototype or benchmark results recorded.
