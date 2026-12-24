# TEAM EVALUATION — <date> · trigger: first review | periodic | self-evaluation
## Work-definition system — detected BEFORE delegating (first review only; update if it changes)
   - Framework / methodology: none | <name> — signals read: <folders/config proving it>
   - Project skills and commands read IN FULL: <path + what each one does> — listing names is not enough, same as with agents.
   - Work already in progress in that system: <active change + proposal/design read + tasks done/pending>; relevant archived history: …
   - Source of truth for the "what": <the framework | PLAN.md>. If it is the framework, PLAN.md §0 links to the active change and no brief goes out without change + task.
## Agreed workflow — state and review (first review and each periodic)
   - Current workflow: <version + user approval date + where it is recorded (per-project file)>. Without a recorded approval there is no current workflow: there is a proposal from the orchestrator, and it is stated as such.
   - Origin: adopted from the project (framework / documentation / previous work) and mapped to owners and gates | proposed by the orchestrator and co-designed with the user.
   - In periodic review: stages that get skipped or get in the way, gates that are surplus or missing → proposed amendment: … — user decision: …
## Full definitions read — subagents in {{agent_directory}} (or the global path for the OS)
   - <name> — full definition read (name + description + instructions): …
   - A list of names is an inventory, not an evaluation: no verdict rests on the inventory alone.
   - (If there were none: proposed roster and justification per role)
## Verdict per subagent — keep | improve (what and why) | create (what is missing) | remove (why it is surplus)
   - Every verdict carries its reason, read from the agent's instructions. Keeping all of them is valid if each one is justified.
## Consistency matrix — mandatory at first contact and at every periodic evaluation
   - One row per agent, no empty cells; an empty or contradictory cell is an improve verdict, never
     silence. Restriction source: harness-enforced | prompt-instructed | inherited-from-parent
     (combine with + when both apply — e.g. a worker that inherits the parent sandbox is not
     harness-restricted by its own file, however its prompt reads).
   | Agent | Use points | Effective tools | Restriction source | Writes | Workflow stages |
   |---|---|---|---|---|---|
   | <agent> | <points> | <tools> | <source> | <area or read-only> | <stages> |

   | Harness | Available isolation | Batch mode | Isolation enforcement | Evidence | Fallback |
   |---|---|---|---|---|---|
   | <harness and version> | <mechanism or unavailable> | <shared / isolated / no batch yet> | <harness-enforced / prompt-instructed / unconfirmed / not applicable, with scope> | <observed probe or documented behavior> | <limitation and shared serial writes, or not needed> |

   - Record one worktree isolation row per harness in use. Append an updated table when the selected mode,
     effective enforcement, or fallback changes. Apply the isolation evidence guidance in evaluate-team.
   - Use points (<agent>): <point>: covered; <point>: improve — <reason>  (one line per agent;
     closed use-point list in the evaluate-team skill, assets/use-points.md; the full list lives
     there, a short summary in each role's description. An uncovered use point is a deferred
     improve with its reason, and blocks delegation only when the current task needs that point.
     The list is closed but revisable at each periodic evaluation, with the change recorded.)
   - Workflow stage owners: <stage>: <agent>; <stage>: <agent>
   - Every improve verdict declares its disposition: <agent> improve — applied | deferred —
     reason: <why> — trigger: <when it is revisited>.
   - Trigger event: <first-contact | periodic-count | major-phase-close | repeated-failure |
     stack-or-conventions-change> — evidence: <what fired it> — date: <YYYY-MM-DD>
## Team for this task — which agents, in which order, each one responsible for what
   - The specialist whose domain touches a decision enters BEFORE that decision, never after.
   - How many coders and of which speciality (language / architecture / subsystem), each with its area and its file list — no overlaps —, and how many subagents run in parallel and why (the design sets no numeric cap).
   - On first review: nothing is delegated until this complete evaluation is in PLAN.md §9 and the orchestrator can point to it.
## Escalation to sub-orchestrators — check per task (escalation rule, see guide)
   - Triggers, one by one (ALL must hold): [ ] Level 2/3 task with 3+ independent, disjoint fronts · [ ] each front needs its own implement→test→review cycle with several agents · [ ] the principal cannot synthesise or re-verify everything delegating directly · [ ] cost of the extra level justified in writing in the plan.
   - Decision: no escalation (missing trigger: …) | escalate — fronts: … · sub-orchestrator per front: … · sub-plan of each front linked from the global PLAN.md: …
   - Guardrails confirmed in each front brief: a single principal · at most one escalation level · sub with no contact with the user · no decisions between fronts · no governance of roster/workflow/permissions · sub does no concrete tasks either.
   - On close (only if escalated): Did it pay off? principal's real margin: … · overhead in tokens/summaries: … · Was any nuance lost between the front and the final report? … · decision on the sub's definition: kept as a template | deleted.
## Orchestrator self-evaluation
   - Plans that fell through / briefs that failed / exhausted cycles / late or avoided stops: …
   - Proposed changes to orchestrator.md: … — user decision: …
   - Effect to check in the next evaluation: …
## Next evaluation — trigger or date: …
