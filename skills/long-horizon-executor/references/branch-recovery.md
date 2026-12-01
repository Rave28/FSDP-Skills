# Branch recovery and scoped continuation

Use this reference only when a consequential route stalls, a scientific premise changes, or different viable workstreams share an important dependency. Do not replace direct execution with a mandatory graph, new protocol, evaluation or collection of status reports.

## Separate the objective, the route and the result

Keep the current owner objective and its acceptance condition fixed unless legitimately amended. Distinguish:

- Required outcome: the specific deliverable, theorem, decision, measurement or execution condition the user needs.
- Route: one proposed sequence of operations and prerequisites that could establish it. Several routes may be alternative sufficient conditions. Their union is not automatically required.
- Result: what was actually established, with exact assumptions, evidence type, source/version, and scope. A counterexample or conditional theorem can be a completed scientific result even when the motivating claim is false or unverified.
- Complementary branch: a useful independent consequence, capability or question that does not itself discharge the required outcome.

When blocked, identify the smallest consequential unsatisfied condition. Classify a missing tool/data/permission as an operational obstruction, a counterexample as a claim-level refutation, and a complete proof of impossibility as a result for its declared class. An exhausted search is not such a proof. Never collapse these into one FAILED status. A failed approach is not by itself a failed research mission.

## Construct a legitimate alternate route

For a substantive alternate path, preserve the original acceptance condition G and its scope. If a route R yields result P, establish that P, together with the actual governing assumptions, entails G. Check the applicability of every assumption and the evidence required by G. A formally stronger statement under stronger unestablished premises is not sufficient. A successful simulation cannot replace a field observation or required authorization. When the alternate route proves only G' or requires a changed premise, record a separate conditional result and leave G open unless a legitimate owner amendment changes it.

Use the route that actually produces the requested outcome, not a route selected because it is easier to declare complete. Independent branches may continue within authorization while a required branch is blocked. Before combining their outputs, confirm compatible versions, assumptions, shared resources, timing and evidence scope. Do not claim independent or parallel agent execution merely because branches are logically distinct.

If a substantive AND/OR proof or dependency graph is needed, use the obligation-graph specialist where available. Do not attempt to encode alternatives as mandatory dependencies in the existing v1 execution ledger. It has conjunctive `depends_on` semantics. Keep an optional route record alongside it; after selecting a sufficient route, create a versioned current ledger with the verified prerequisites of that route and all still-required common dependencies. Preserve the former route, its unmet requirements and the explicit reason for the new projection. Never remove a required obligation merely to satisfy the validator. The validator does not establish that the selected route entails the acceptance condition.

## Preserve results through a pivot

Record the decisive evidence that changes the route. Retain a verified lemma, counterexample, model, calculation, interface or executable tool as its own result, not only as a narrative about the failed approach. State what it enables and what would invalidate that reuse. A blocked empirical objective can coexist with a verified mathematical theorem about a declared model; do not relabel the theorem as empirical evidence.

When a premise, artifact or governing objective changes, trace the affected result and its dependent consumers. Keep historical results with the assumptions under which they were established. For each affected current use, either demonstrate that the new conditions still imply the old premises, rederive the result, or reopen the dependent acceptance claim. Recheck only affected outputs and needed interfaces. Do not infer that an unaffected artifact is currently executable simply because its mathematics survives. Keep sound independent branches available.

On repeated continuation, name what changed since the previous attempt. Retry if there is new evidence, a meaningfully different method or a justified recoverable transient failure. Otherwise switch to a distinct ready branch, obtain the actual missing prerequisite when possible, or report the scoped hold. No automatic repeated retries, indefinite work, arbitrary branch-count quotas or mandatory fresh-context experiments. Stop when the in-scope deliverable is fulfilled or genuinely blocked; in authorized open inquiry, retain the next scientifically meaningful question instead of fabricating another delivery milestone.

## Worked example: alternate inference and changed assumptions

Illustrative exact model, not a field measurement. The target is D = x1 - x2 for a fixed state. Direct readings of x1 and x2 are unavailable. A permitted alternate route supplies exact y1 = x1 + b and y2 = x2 + b with a justified common offset b. Then D = y1 - y2, without estimating b. If y1=7, y2=4, D=3. The absolute x1 remains unresolved: (x1,x2,b)=(7,4,0) and (6,3,1) agree on the observed data. The two conclusions must not be conflated.

The direct absolute-readout branch may remain blocked. The alternate difference route meets the exact model-level acceptance condition for D. A separate ambiguity result for x1 is complete on its own criterion; it cannot discharge an absolute-value target. If the goal requires an actual physical difference, the common-offset premise and measurements require appropriate real evidence; this toy proof cannot supply it.

If the model changes to y1=x1+b1 and y2=x2+b2 without the common-offset constraint, the pair (x1,x2,b1,b2)=(7,4,0,0) gives D=3, while (6,4,1,0) gives D=2. Both give the same observations. The former exact difference is no longer justified in the changed model; retain the conditional theorem and reopen its current use. With a separately justified bound |b1-b2|<=epsilon, derive |D-(y1-y2)|<=epsilon. This is a different, bounded result. It may still suffice for an explicitly defined decision margin, but not for exact recovery.

A v1 ledger can retain the blocked direct route and checked common-offset route as distinct tasks. The target's current mandatory dependencies are the justified common-offset premise, the exact observations, and the checked alternate derivation, rather than every possible route. The semantic sufficiency argument above is needed in addition to any structural checkpoint pass.

## Optional compact branch record

Use prose or a small table unless machine-readable state is useful. These fields are optional and are not enforced by the v1 validator:

`goal_and_acceptance`, `authority_and_scope`, `route_id_and_version`, `required_or_alternative_or_complementary`, `prerequisites_and_current_evidence`, `claimed_action`, `observed_action_or_NOT_RUN`, `result_and_validity_conditions`, `relation_to_original_acceptance`, `blocked_or_refuted_condition`, `affected_consumers`, `surviving_results`, `next_executable_action`, `revisit_condition`.

Record exact locators for actual actions and checks; do not imply execution from a proposed command. If the governing goal or state is disputed, reconcile it before changing a dependent artifact. Use scoped authorization and rollback records only for consequential mutations; they do not create permission. For file delivery, apply artifact integrity verification when needed, not to every text response. If the current host lacks a needed capability, record that branch NOT_RUN or BLOCKED as appropriate and continue lawful useful work that does not depend on it.
