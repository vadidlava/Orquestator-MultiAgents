# Evaluation record — PLAN.md §9 form

The shape of one evaluation record in PLAN.md §9, mandatory at first
contact and at every periodic evaluation. §9 is append-only: a new
evaluation appends a new record; the LAST matrix, team line,
stage-owners line, trigger-event line and per-agent verdict are the
current ones, and earlier records are history, never rewritten.
`scripts/validate-evaluation.py` checks this form mechanically; whether
the verdicts are justified stays human judgement.

```markdown
## 9. Team evaluation
   - Trigger event: <first-contact|periodic-count|major-phase-close|repeated-failure|stack-or-conventions-change> — evidence: <what fired this evaluation> — date: <YYYY-MM-DD>
   - <agent>: <keep|improve|delete|create> — <reason read from its instructions or from evidence of use>
   - Improve disposition: <agent> — applied
   - Improve disposition: <agent> — deferred — reason: <why not now> — trigger: <when it is revisited>
   - Team for this task: <agent>; <agent>; <agent> (assigned in this order)
   - Workflow stage owners: <stage>: <agent>; <stage>: <agent>
   - Use points (<agent>): <point>: covered; <point>: improve — <reason>
   | Agent | Use points | Effective tools | Restriction source | Writes | Workflow stages |
   |---|---|---|---|---|---|
   | <agent> | <its use points> | <tools actually available> | <harness-enforced|prompt-instructed|inherited-from-parent> | <area it writes, or none (read-only)> | <stages it owns> |

   | Harness | Available isolation | Batch mode | Isolation enforcement | Evidence | Fallback |
   |---|---|---|---|---|---|
   | <harness and version> | <mechanism or unavailable> | <shared / isolated / no batch yet> | <harness-enforced / prompt-instructed / unconfirmed / not applicable, with scope> | <observed probe or documented behavior> | <limitation and shared serial writes, or not needed> |

   - Next trigger: periodic evaluation after <n> delegated tasks (per-project count set with the user).
   - Sequence: the complete panorama existed and the deviation-stopping workflow gates were defined by the architect before any code was delegated.
## 10. Resumable state
   - Delegations since last periodic evaluation: <n> / trigger <n>
```

Field rules:

- **Trigger event** — what fired THIS evaluation, with its evidence and
  date. One of the five closed types; no other type is recorded.
- **Verdict** — one line per evaluated agent, each with its reason.
  Every agent named in the team or as a workflow stage owner has one.
- **Improve disposition** — one line per *improve* verdict: `applied`,
  or `deferred` with both a reason and a trigger. An uncovered use
  point is an *improve* deferred this way; it blocks delegation only
  when the current task needs that use point.
- **Team for this task** — the agents for this task, in order,
  separated by `;`.
- **Workflow stage owners** — every workflow stage with its owning
  agent, `<stage>: <agent>` pairs separated by `;`.
- **Use points** — one line per matrix agent, listing the role's
  closed use points (`assets/use-points.md`), each marked `covered`
  or `improve — <reason>`. No point is left unmarked, and no `;`
  inside a reason.
- **Consistency matrix** — the exact header shown, one row per
  evaluated agent (and per team / stage-owner agent), no empty cells:
  an empty or contradictory cell is an *improve* verdict, not silence.
  *Effective tools* are the tools actually available to the agent, not
  the declared profile. *Restriction source* says what actually holds
  the agent's restrictions: `harness-enforced` (the harness itself
  denies it), `prompt-instructed` (only its instructions say so), or
  `inherited-from-parent` (it inherits the parent's permissions and
  its definition cannot narrow them); combine with `+` when more than
  one holds, e.g. `harness-enforced+prompt-instructed`. Never record
  a prompt-only restriction as harness-enforced: that is false
  assurance.
- **Worktree isolation** — one companion row per harness in use. Use the
  latest table and append an updated table when the selected mode,
  effective enforcement, or fallback changes. Mark the mode as planned
  or observed and state whether the evidence is observed or documented.
  Record the limitation and shared serial
  writes when isolation is unavailable. Review this table from evidence.
  The validator's mechanical checks cover the per-agent table.
- **Next trigger / count** — the periodic trigger as a count of
  delegated tasks in §9, the running count in §10; after a periodic
  evaluation a reset line (`...: 0 / trigger <n>`) is appended to §10.
- **Sequence** — whether the complete panorama existed and the gates
  were defined before any code was delegated, or that implementation
  started without them (a recorded failure).
