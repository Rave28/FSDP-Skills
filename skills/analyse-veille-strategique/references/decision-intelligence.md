# Decision intelligence: usable information before an action expires

Load this only when timing, hidden conditions or jointly constrained choices can change the recommendation. Use ordinary direct reasoning when sufficient.

## Decision sensitivity (O1)
State the objective, admissible actions (including hold/defer where lawful), hard constraints and the current information. Construct plausible rival explanations from the evidence, not arbitrary strawmen. For each declared world w, identify the acceptable action set A(w) under the actual objective and constraints. A nonempty intersection is a common acceptable action, not proof of optimality. If it meets the needed objective and further information cannot improve a material result within the remaining window, proceed with the smallest authorized step. Otherwise identify the observation that distinguishes action-relevant worlds, its expected contrast, lawful acquisition cost, latency, and rejection or review criterion. If no lawful observation or common action is available, keep the decision unresolved or propose an authorized reversible fallback. Do not invent a probability distribution or claim the set of worlds is exhaustive unless justified.

Keep an exploratory scanning channel for unanticipated threats, mechanisms and opportunities; an existing decision question is not the boundary of all strategically useful discovery.

## Temporal eligibility and actionability (O2)
Separate event/effective, publication, receipt/availability to the actor, verification, actual decision, completion and final feasible deadline. Use exact source/version identity. A current copy of a revised statistic does not establish the earlier vintage; a later analyst retrieval does not prove or disprove earlier actor access. Exclude known-late evidence from a historical decision basis, retain as retrospective or future context. A date without time/zone cannot establish within-day timing. Missing facts are UNKNOWN.

For a declared serial pipeline, let r be the time all relevant information is ready for the remaining stages, tau the remaining elapsed time including review/approval/implementation delays, and D the completion deadline. The timing margin is D-(r+tau). A nonnegative margin is only a model-conditioned timing result. Also require that the admissible evidence was available/verified before the decision cutoff; the action might need resources, access, authority or a reservation even when time permits. For parallel stages, use the actual dependencies/critical path rather than adding all durations. Unknown readiness/completion cannot yield a timely guarantee; a known late stage can already refute one. Retain correlated uncertainty in the same complete declared timing worlds, with explicit scope. One late admissible world disproves all-world timeliness. A finite sample of timely worlds does not prove the rest are timely.

A late observation may affect a later or different decision. Do not discard it globally. Compare waiting for the observation against acting now, partial/reversible action, or a fallback. Check whether waiting itself closes the action set.

## Paired-world comparison (O6)
For same objective and units, preserve rows `(world, loss(A,w), loss(B,w))`. A weakly dominates B on the declared worlds when max_w[L(A,w)-L(B,w)] <= 0. Strict improvement somewhere is a separate condition. Report worst-case losses and regret separately; neither follows from marginal range ordering alone. Example: A has possible losses {0,2}, B {1,3}. Pairs (0,1),(2,3) imply A dominates B; pairs (0,3),(2,1) do not. Without known pairing, retain alternative couplings or justified outer bounds rather than inventing them. For several noncommensurable objectives, show tradeoffs and conditional selections without invented weights.

### Small exact information-value example
With loss rows A=(0,8), B=(8,0), H=(3,3), the best single action before observing the state is H with worst-case loss 3. An ideal free signal that arrives before the cutoff splits the two worlds into singleton observation cells: choose A or B respectively, loss 0. If the signal is verified only after the action expires, the earlier loss remains 3. With real costs, uncertain observations, delays or changing feasible actions, recompute under those actual conditions. No real market payoff is implied.

For explicitly supplied small rational finite models use the optional `scripts/decision_math.py` (standard library). Import from the scripts directory:

```python
from decision_math import minimax_by_observation, paired_difference
loss = [[0, 8], [8, 0], [3, 3]]
assert minimax_by_observation(loss, [[0, 1]])[0] == 3
assert minimax_by_observation(loss, [[0], [1]])[0] == 0
assert paired_difference([(0, 3), (2, 1)]) == (-3, 1)
```

For a partition of declared worlds into observation cells, independently choose the feasible action minimizing the maximum cell loss; then take the maximum of those minima. This is exact for one deterministic action per cell, with no shared across-cell obligations. A matrix row is an action, column a common world, `None` means explicitly unavailable (not unknown numerical loss). Nonanticipation is built into choosing one action per cell. If a cell has no feasible action the result is `(None, None)`. The helper accepts exact rational inputs (integers, Fraction, rational strings) and checks partition coverage; it neither discovers the world model nor estimates costs, timings or actual policy effectiveness. Do not extend the result to coupled multistage, randomized, dynamic, or probability-based policies without a suitable model.

## Joint feasibility (O9)
Before recommending several actions, account for shared people, budget/cash at each cutoff, capacity, data, time, protected commitments and legal/authority limits. Example: two projects cost 6 units each with budget 10. Both feasible alone, not together. Select a feasible subset/sequence and explain the forgone opportunity; distinguish a witness from a global optimum. Future expected receipts are not necessarily spendable now. A high priority score is not permission or resource feasibility. Keep legal or safety hard limits outside ordinal scoring. For complex allocations, use the appropriate available constraint, robust intervention or financial specialist only if it can materially improve the result.

## Compact action brief
Decision and owner | options and protected constraints | admitted observations/cutoff | action-sensitive ambiguity | proposed discriminator and acquisition time | feasible fallback | evidence/permission status | expected completion and deadline | conditional recommendation | review/reversal condition.
