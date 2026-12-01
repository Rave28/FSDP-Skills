# Joint temporal feasibility (v1.1)

Use `scripts/temporal_projection.py` only for a consequential finite ordering problem with admitted timestamp windows or relative lags. It is an optional advisory checker, not a timestamp parser, evidence authenticator, causal estimator, or permission engine.

## Input contract

Use a JSON object with `claim`, `clock`, `events`, `relations`, and `requirements`. Choose **one common integer tick axis** and state its origin, unit, alignment and resolution in `clock`; choose interval endpoints conservatively. A date-only observation spans the supported date interval. Do not choose an arbitrary timezone or round a continuous-time strict inequality to a positive tick without justifying that discretization. If clocks cannot be aligned, leave the relevant absolute bounds null; use independently supported relative lags only. Split into separate records if no common axis is justified. Bounds are inclusive; `null` means unbounded on that side, not zero.

- Event: `id`, `kind` (typed event role), `window: [lower, upper]`, `evidence`. Optional `information` or `consumer` binds the as-of role below. A null/null window declares no absolute constraint.
- Relation: `id`, `before`, `after`, `min`, `max`, `evidence`, meaning `min <= t_after - t_before <= max`. At least one bound must be present. Negative lags are allowed. Relate observed clock differences or delays, not a hypothesized causal requirement.
- Evidence: `locator`, `revision`, `inspection` (`OPENED`, `REPORTED_ONLY`, `UNINSPECTED`), `admitted` (boolean set by the receiving analyst under applicable admission policy). These are declarations, never authentication. Exclude unadmitted observations; admitting a report is explicitly conditional and reported in output. Uninspected material cannot be admitted. Review source identity, units, clock calibration and applicability outside this script. Do not label a publication date as access or a report date as event time.
- Requirement: `id`, `before`, `after`, `min`, `max`, `kind: ORDER`, `reason` (why this is necessary). All listed requirements form a conjunction. Different competing explanations or alternative pathways need separate records; do not conjoin their conditions. Requirements never become baseline evidence.
- For `kind: AS_OF`, add `information: {id, revision, consumer}` and require a nonnegative lower lag. Bind `before` to an admitted `availability` event with the exact same information object and `after` to an admitted `decision` event with matching `consumer`. Publication, effective date, a different revision or a different recipient cannot substitute for availability. Actual use by the decision-maker needs separate evidence.

All record IDs must be unique. Limits: 128 events, 512 relations and 128 requirements; a larger problem may need a separately reviewed solver. Use exact original source references outside the bounded input. Run:

```sh
python -B scripts/temporal_projection.py examples/temporal-case.json
python -B -m unittest discover -s tests -v
```

## What is computed

Represent every bound as a difference inequality `t_j - t_i <= w`, including absolute bounds via a zero-origin node. Compute shortest-path closure; a negative diagonal detects an inconsistent baseline. For a consistent graph, the exact feasible lag interval for events i,j is `[-d(j,i), d(i,j)]` with missing paths unbounded. Add the required inequalities only to a separate copy to check simultaneous feasibility. Integer difference constraints admit integer feasible potentials: shortest distances from an artificial zero-edge source, shifted to make the origin zero, give a witness. To witness violation of an integer lower bound L, constrain the lag to at most L-1 (analogously for upper bounds). This construction and the exactness of shortest-path lag bounds hold for the stated difference-constraint model, not arbitrary continuous, disjunctive, or nonlinear timestamp correlations. Computation uses O(n^3) time and O(n^2) space per closure.

## Interpret output

- `INCONSISTENT_EVIDENCE`: admitted facts cannot coexist. Do not use vacuous implication to declare a claim true or false. Review source constraints.
- `ORDER_CONTRADICTED`: at least one bound requirement is impossible in every compatible schedule. `JOINT_ORDER_CONTRADICTED`: each bound requirement may be individually possible but their conjunction is impossible. Either rejects the specified necessary ordering, not every alternate cause.
- `ORDER_SUPPORTED`: all requirements hold in every schedule compatible with admitted facts. Does not prove mechanism, effect, user access beyond declared evidence, or actual historical use.
- `ORDER_AMBIGUOUS`: compatible schedules both satisfy and violate the conjunction. `TIME_UNAVAILABLE`: at least one unsatisfied-by-entailment requirement has no finite lag bounds; absence of absolute time alone does not force this verdict when relative constraints suffice.
- `BINDING_UNRESOLVED`: an exact AS_OF source/version/recipient binding is missing or unadmitted. Independently impossible bound requirements still take precedence. Never promote an available time from another revision to the target revision.

The output includes exact lag bounds per bound requirement, excluded IDs, conditionally admitted reports, a digest of the entire input, a satisfying schedule if available and a violating schedule if a bound requirement is not entailed. A schedule is a mathematical witness, not observed history. No satisfying schedule is issued when any binding remains unresolved. Recompute against the changed exact input; do not reuse a result digest on another record. An unresolved binding can require new source evidence rather than another calculation.

## Worked obstruction and scope

A,B,C each occur in [0,2]. Suppose the necessary conditions are B-A>=2 and C-B>=2. Each condition alone is feasible, but together they require C-A>=4 while every admitted schedule has C-A<=2. The example returns `JOINT_ORDER_CONTRADICTED` without treating the hypothesized lags as observed facts. The same issue arises in multi-stage interventions, instrument latency chains, and decisions purportedly using data released only after earlier steps.

When uncertain absolute timestamps share a clock, a verified relative lag can establish order even when windows overlap or no absolute time is available. Preserve that information; do not erase it by independently widening each clock window. Do not claim the correlation is verified merely because the checker supports it. For a generalized historical admission contract, keep the domain owner (e.g. REFLEX vintage provenance) controlling.
