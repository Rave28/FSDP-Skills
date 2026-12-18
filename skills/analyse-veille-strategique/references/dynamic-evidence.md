# Dynamic evidence, preparation, and future-sensitive knowledge reduction

This optional operation extends static information-value analysis to observations/actions that change the available state, options, time and resources. Use direct reasoning, the existing `decision_math.py`, or a fixed sequence if adequate. A good exact direct comparator may match every adaptive result.

## Construct the decision model

For `python -B scripts/run_discovery.py dynamic MODEL.json`, supply:

- `states`: nonempty map of latent state ids to `{"terminal":["terminal_id",...],"observe":{"op_id":[["label","successor_state"],...]}}`. Include persistent world identity, rights, reservations, preparation, remaining opportunity, measurement exposure or other history in the state whenever needed for future consequences. Explicitly represent all possible observation/successor pairs, including missing outcomes. The same label can lead to multiple successor states. A missing operation key means the action is not offered/eligible in that state; not a missing numerical estimate.
- `initial`: nonempty distinct state ids consistent with currently admitted evidence. Do not infer independence, probabilities, or an exhaustive world set from incomplete observations.
- `operations`, `terminals`: disjoint action maps with `cost`, `time`, `load`, all nonnegative integers, time positive. `deadline` and `capacity` are explicit nonnegative integer remaining elapsed time and shared path load. Costs may be scaled exact rational units, but must have a common meaning. Terminal options must already satisfy the protected target in the states where offered, including rights and quality. HOLD/STOP is a terminal only if the objective explicitly admits it. State changes can open or close future actions, but resource use here is public and additive, not replenished; encode changing availability in states and use another model if these resource semantics are inadequate. Optional `scope`, `objective`, `unit` annotate the model; they do not establish source truth.
- At most 256 states, 10 one-use operations and 256 terminals. No implicit external action, probability, causal attribution or repeated probing. If the real model has action-dependent probabilistic loss, arbitrary repeated interventions, private costs, adversarial clocks, or hidden coupled resources, use the appropriate model/Skill rather than pretend this is exact for it.

A pure observation keeps the underlying state if it does not change the modeled world. A preparation or test that changes capabilities, evidence availability, commitments or future options explicitly uses successor states. A single operation can reveal common evidence for several decisions, but count the shared burden once only if the actual acquisition is shared, and model the combined target and shared resource constraints jointly. Compare against individually prepared alternatives with all costs included. Never treat evidence gathered for one purpose as authorized for another.

## Exact conditional policy

Let C be the current compatible state set, t and l remaining time and load, R remaining operations. Let D(C,t,l) be the minimum public cost among terminal actions common to every state in C and within both budgets (infinity if none). For an operation q admissible in every state and within resources, let C(q,y) be the union of successors for outcome y. Then

```
V(C,t,l,R) = min( D(C,t,l),
    min over admissible q in R [c(q) + max over possible y
      V(C(q,y),t-time(q),l-load(q),R-{q})] ).
```

If any outcome has no feasible continuation, that operation cannot supply a robust policy. The recurrence follows by induction on the number of remaining operations: terminal actions are all admissible stops, and every nonterminal policy chooses one common first operation and a nonanticipative continuation for each observable outcome. Because costs are public and accumulated along a path, the max of branch costs gives the exact worst case within this declared model. Cache only the complete sufficient state `(C,t,l,R)` and fixed-order contract; do not merge states whose future action options differ. The engine prefers a direct terminal when it ties a more complex policy.

The CLI compares `direct` (no probe), `adaptive`, and `best_fixed` (one precommitted probe order, with observation-dependent terminal stopping but no skipping the next probe). Full permutations suffice for that comparator because a shorter order is a prefix and can stop at the same terminal. If a richer nonadaptive policy with skipping is relevant, declare and compare it separately rather than mislabel this comparator. Computational caps return `LIMIT_EXCEEDED`, not an infeasibility proof or a partial optimum. Replay verifies all modeled branches, eligibility, no repeat/skip, cumulative resources and the worst-cost witness. The result is a policy within a model, not authority to collect data, run a trial or act.

## Future-sensitive reduction and retention

Do not merge compatible states solely because their current terminal recommendations coincide. For the optional strong quotient check, `projection` expects `{ "model":MODEL, "mapping":{"state":"class",...} }` covering every state. Members of a class must have the same terminal eligibility and, for every available operation, exactly the same set of (observation, successor class) pairs. Public resource costs are shared by definition. This relation preserves common admissible actions and all future successor-class cells, so induction on remaining operations preserves the recurrence and feasibility under the stated model. If it fails, retain the counterexample and either keep the distinctions or justify a narrower target-specific sufficient projection; failure of this sufficient check is not proof every possible reduction fails. The quotient is not a claim about a physical state, hidden user identity, real completeness or receiver learning.

When a source changes, preserve valid independent witnesses and only revise dependent decisions. A previously valid exact input receipt is not automatically valid on a new revision. A lawful shared resource may reduce cost; a new unknown dependency may instead invalidate reuse. Prefer actual local source recovery or direct analysis over a fabricated model.

## Operational boundaries

A direct common action can dominate any further probe when costs or deadlines are adverse. A preparation that never unlocks a relevant choice has no information value for this target. Delayed evidence may be useful for a later decision, not the expired one. Repeated shared-bias measurements may add no distinction. Missing evidence never establishes zero or failure. Test whether the acquisition changes the system (assessment exposure, depletion, deadlines, option preservation); do not apply passive VOI formulas to changed worlds. No historical candidate's computational success establishes this Skill's behavioral uplift. For exact claims use [claim and transfer](claim-and-transfer.md); for field studies use the original admitted protocol, not this generic tool as a replacement.

## Compatibility with the original exact rational-horizon model

The bounded engine above is not the same contract as [dynamic-acquisition.md](dynamic-acquisition.md). `dynamic_policy.solve(model)` dispatches on an explicit `horizon` (legacy rational) versus `operations`, `terminals`, `deadline`, `capacity` (bounded). Mixed contracts are rejected. The rational route retains exact Fraction values and `act`/`query` policy nodes, may revisit a query within its declared horizon, and assumes common costs in the current cell. `solve_rational_horizon(model)` is the original implementation. `solve_bounded(model, order=None, max_nodes=...)`, `best_fixed`, `replay`, `check_projection` and `quotient_model` use the newer bounded contract. Its public integer costs, one-use probes and `terminal`/`operation` nodes are not an automatic encoding of rational state-dependent terminal costs. Do not use its fixed-order or replay routines on the legacy result. For a small rational model use the original algorithm and explicit branch verification, or derive directly.
