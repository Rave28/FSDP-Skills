# Constructive refinement patterns

Use these optional operations when the user's existing concept needs more than presentation. Do not force divergence if the desired function already has a satisfactory direct realization.

## From an idea to a different mechanism

Describe a candidate as a function, operating envelope, inputs, actor or beneficiary, mechanism, observable consequence, interface and unresolved assumption. Distinguish a proposed realization from an existing working implementation. Compare alternatives on the same target and constraints before calling one better.

| Operation | Change | Useful question | Failure boundary |
| --- | --- | --- | --- |
| Mechanism substitution | Replace how the effect occurs | Is the current component actually necessary? | New mechanism does not realize the same required behavior. |
| Representation change | Retain only the relevant distinctions or introduce a needed primitive | Can a smaller or different object answer the actual question? | Lost information matters to the original target. |
| Timing change | Move observation, action or verification to a useful instant | Is the decision still feasible after the new information arrives? | Deadline or settlement condition is missed. |
| Conditional branch | Select a realization after a lawful observation | Do different compatible situations need different actions? | The branch depends on hidden or late information. |
| Constraint transformation | Relax an optional premise or add a permissible resource | Which obstacle disappears, and what new trade-off appears? | A hard constraint or user objective has changed without disclosure. |
| Interface invention | Connect complementary functions through a specific contract | What intermediate property lets one component supply the next? | Unit, time, meaning, resource or authority mismatch. |
| Objective refinement | Separate the true benefit from its proxy | Is the same target attainable by a less restrictive mechanism? | The proposed new goal is mistaken for satisfying the old one. |

## Worked example: a report is not necessarily a full-state mirror

Initial idea: synchronize every record to a remote device before it can show a warning. Intended function: warn whenever the sum of two nonnegative loads exceeds a declared limit K. The full-state mirror additionally supports arbitrary queries on the records; keep that as a separate capability if it matters.

Candidate A transfers both loads x and y. Candidate B computes the threshold predicate 1[x+y>K] at the source and sends it with a time/identity contract. If the source sees both loads, the exact predicate suffices for this particular warning under reliable, timely transmission. It cannot answer arbitrary follow-up questions or recover the loads. A summary is not a general substitute for the mirror. Candidate C sends an interval [l,u] that soundly contains the sum; certify above-threshold when l>K, certify no crossing when u<=K, otherwise report uncertainty. This can support a bounded follow-up query at the cost of unresolved cases. If the source cannot observe both loads, or message delivery is too late, B's simple sufficiency claim no longer applies.

This is a conditional design distinction, not tested latency, customer demand or a globally optimal encoding. Preserve A if rich downstream queries are required. Consider the encoding specialist only if a genuinely new communication mechanism is the task.

## Worked example: shared resource changes the design

Two proposed features independently consume 6 units of one worker's capacity in the same interval; total capacity is 10. Each feature alone fits, but enabling both at full service does not. Do not select the pair by separately rating each feature feasible. Construct one feature with deferred execution, reduce service demands if the user permits, add capacity if available, or preserve distinct options. An exact joint schedule must also respect dependencies and deadlines; total capacity alone need not suffice.

A useful refinement can therefore be a new operating arrangement rather than a smaller version of the original product. Compare the attainable outcomes and rejected commitments, not the number of features retained.

## Selection without artificial convergence

A variant is substantively different if its causal pathway, information requirements, feasible actions, affected population, operating constraints or attainable guarantee changes. Keep such alternatives when they are complementary. A simple dominated variant can be dropped if the dominance assumptions are stated. Do not infer a ranking from missing data. For a consequential transfer or uncertainty comparison, preserve joint feasible worlds, the actual target and the evidence level; see the entrypoint's optional semantic reference.
