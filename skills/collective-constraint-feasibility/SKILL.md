---
name: collective-constraint-feasibility
description: >-
  Analyze a scheduling, allocation, assignment or resource-sharing problem when individually or pairwise feasible requirements may be jointly infeasible. Construct the full shared-resource constraint system, identify a valid witness assignment or a scoped infeasibility obstruction, and distinguish hard constraints from negotiable preferences. Use for cross-task resource coupling, timetable repair, staffing or capacity allocation. Also use for minimal admissible repair, decomposition, cut or conflict certificates, and exact optimality bounds when the complete shared model permits them. Do not trigger for routine sequential plans, pure AND/OR dependency routing, FET-native execution, or an unsupported assertion of global optimality without a complete model or solver proof. Also use for simultaneous-resource assignment and exact permitted additive repair beyond one-resource flow reductions.
---

# Collective Constraint Feasibility

## Distinct problem

Determine whether **all** hard requirements can hold *in one shared feasible assignment*, not whether each requirement or pair can be satisfied in some possibly different assignment. Local consistency is not global feasibility. Preserve existing domain-native solver and timetable authority; this Skill does not alter schedules or run a hidden solver by default.

## Inputs

Take variables, finite domains or permitted continuous ranges, hard constraints, soft preferences, shared resources/capacities, time windows, unavailable slots, immutable assignments and the actual validation authority. Record source/version and whether the full specification is available. State any assumptions added by the analyst instead of silently adopting them.

## Procedure

1. **Model one shared assignment.** Define all task variables, resources, capacities and couplings. Ensure that a teacher, room, machine, pipe segment or agent is the *same resource* across constraints, not a fresh copy per pair.
2. **Separate hard and soft conditions.** Label immutable safety/legal/institutional conditions, actual capacity and contractual limits, plus preferences and convenience. Do not relax a hard condition to create a desired witness without explicit new authority.
3. **Check collective rather than pairwise feasibility.** Examine all simultaneously binding conditions. For discrete assignments, use an authorized exact solver or a transparent finite proof when required. Never infer joint feasibility from each pair passing, a greedy local repair or a successful schedule fragment.
4. **Find a witness or an obstruction.** For `FEASIBLE_WITH_WITNESS`, provide every affected assignment and check the actual hard constraints. For `INFEASIBLE_IN_MODEL`, provide a logically sufficient obstruction or exact solver certificate under the declared domain. If no complete model/proof exists, use `UNRESOLVED`, not a universal impossibility claim.
5. **Apply limited certificates correctly.** Hall-type neighborhood inequalities characterize one-to-one matching in an appropriate bipartite graph, but do not alone solve arbitrary timetables with precedence, multi-period coupling and weighted soft goals. Capacity totals are necessary but may be insufficient. Shared-resource duplicates must not be counted as independent capacity.
6. **Suggest a lawful repair.** If blocked, identify a minimal *candidate* scope expansion, extra resource, different time window or explicitly relaxed preference. Do not claim the repair is minimal without an exact proof. Keep the original problem distinct from any changed-constraint variant.
7. **Bind output to project-native authority.** Native FET/timetable verifiers, school policy or operator approval control real deployments. Do not write grades, change class schedules or declare institutional acceptance merely from a generic feasibility result.

## Output

Return a **collective feasibility record**: `model_and_source`, `variables_domains`, `hard_vs_soft`, `shared_capacities`, `joint_witness_or_obstruction`, `verification_scope`, `constraint_conflicts`, `repair_options`, `native_verifier_needed`, and `next_exact_step`.

Read [joint feasibility contrasts](references/joint-feasibility-contrasts.md) for positive/negative examples. `obligation-graph-router` owns alternative logical prerequisite routes, not a quantified shared resource assignment; `planning-and-task-breakdown` owns ordinary sequential work.


## Optional exact repair and optimization extension (v1.1 candidate)

Use this section only when the user actually needs an improved assignment, a provable repair minimum, or a stronger obstruction. Retain the original feasibility record and authority boundaries above. Define the repair menu and objective independently of the original hard requirements. A numerical edit penalty is a declared modeling objective, not an authorization to trade away protected obligations. Count a jointly applied package once; include incompatibilities, prerequisites, resource identities, and unavoidable side effects. Do not treat an inclusion-minimal conflict or repair as minimum-cardinality or unique cause.

- **Decompose with a valid boundary.** Separate allowed discrete modifications from the conditional assignment problem. If a fixed plan fails, derive a necessary condition that excludes the plan and, when justified, other failing plans. A failed greedy search or arbitrary solver timeout supplies no such condition. Check the complete final assignment, not independent local witnesses. For relaxations restricted to deleting explicitly negotiable constraints, every valid removal set must hit every infeasible core; hitting all cores is sufficient only with the full immutable constraints and a complete feasibility oracle. A core containing only protected constraints proves that the authorized removal menu cannot repair it. For replacements, additions with side effects, or nonmonotone changes, rederive each cut; do not reuse deletion-only logic.
- **Use cut deficits for additive networks.** For a single-commodity integral source-sink flow, fixed topology, and binary actions with nonnegative additive edge capacity increments, the required demand D is feasible iff every directed cut has capacity >= D under the SAME selected plan. Each deficient cut gives a globally valid covering inequality on repair actions. Near-minimal cuts matter: the exact gain is the minimum of baseline cut slack plus the actual increment on that cut. A cut may explain why expanding one bottleneck merely exposes another. Do not encode general timetables, simultaneous multi-resource tasks, or multicommodity flow as this model without proving correspondence.
- **Strengthen and certify bounds.** Use residual knapsack-cover inequalities for indivisible actions; clipping contributions at the residual deficit preserves all binary feasible repairs. Verify nonnegative rational combinations against declared objective coefficients. When separately certified bounds involve disjoint action supports and integer edit weights, round each lower bound upward before summing. Do not count a shared action in several blocks or claim a bound equal to the optimum without a feasible witness or complete exclusion proof. Retain fractional/integer gaps and cases where no improvement is achieved.

For the bounded network representation, run `python -B scripts/repair_cuts.py examples/chain.json` and independently replay the certificate with `--verify ANSWER.json`. `--dual TERMS.json` and `--block-dual BLOCKS.json` verify declared rational bounds, not automatically find the best dual. The solver enumerates at most 16 binary actions with cut-based rejection, not an arbitrary MILP or a native timetable solver. Use [repair contract and proofs](references/repair-certificates.md) for input/output semantics, examples, and limits. Reject invalid input or incomplete certificates; no universal runtime advantage or real-system feasibility follows from passing local checks. Use a verified compatible exact solver or a domain-specific proof for larger or more general systems.

When a numerical optimizer reports optimality, an independently replayed feasible witness with a better objective refutes that reported optimum for the same model. Check model identity and the actual solver matrix, not just its status or reported gap. Preserve the conflicting run; inspect formulation and solver options such as presolve before attributing cause. A successful diagnostic rerun does not certify every solver/version.

## Optional simultaneous-resource repair (v1.2 candidate)

When one option consumes several resources simultaneously (e.g., an offered room/worker pair), do not reduce it to independent resource matchings. Use [joint-resource repair contract](references/joint-resources-contract.md) and `python -B scripts/joint_resources.py examples/joint-resources.json`. Enumerate one declared option per task under a common capacity vector, with weighted additive capacity actions, prerequisites and forbidden pairs. The memoized remaining-capacity recursion and ordered complete menu search give a witness and a model-scoped minimum or impossibility; search limits remain unresolved. Preserve the original cut and dual certificates for genuine single-commodity cases. Run `python -B -m unittest discover -s tests -v` for the original-operation replay and new exact checks. No authority to relax, purchase, allocate or deploy.
