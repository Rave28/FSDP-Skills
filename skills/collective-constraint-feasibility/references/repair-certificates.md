# Repair cuts and exact certificates (v1.1 candidate)

## Model and proofs

Let E be the arcs of a finite directed network with distinct source s and sink t. Base capacities c_e are nonnegative integers. Every allowed binary action a contributes nonnegative integral increments delta_ea; the chosen subset must satisfy all declared compatibility and prerequisite constraints. Demand D is nonnegative integral. The objective is the sum of positive integer weights of selected actions; a weight is a declared edit penalty, not a financial project-selection rule. Zero actions are allowed. No additional timing, indivisibility, commodity labels, or cross-resource constraints are implicit.

For a source-side set C containing s and excluding t, only arcs from C to its complement cross the cut. Write c0(C) for baseline capacity and g_a(C) for action a's total increment across those arcs. The flow-cut theorem and integral-flow construction imply

    D is feasible at y iff c0(C)+sum_a g_a(C)y_a >= D for every C.

Subtract baseline maximum flow F0 from both sides of the min-cut expression for maximum flow:

    F(y)-F0 = min_C [c0(C)-F0 + sum_a g_a(C)y_a].

Thus a positive gain target h requires sufficient increments on every cut whose slack is below h, not only the original minimum cuts. This is a finite-model exact statement. Negative increments or topology changes would require rederivation.

### Deficit cuts and residual cover

For a cut with positive deficit d=D-c0(C), the unstrengthened repair condition is sum g_a y_a >= d. For any subset R of actions, let r=d-sum_{a in R}g_a. If r>0 then every binary feasible repair satisfies

    sum_{a outside R} min(g_a,r)y_a >= r.

Proof: the actual contribution from R is at most its total capacity; outside R the untruncated contribution must reach r. If a selected outside action alone contributes at least r, its clipped contribution reaches r. Otherwise clipping does not affect any selected outside action. This is a necessary inequality, whether or not all R actions are actually selected. R is a hypothetical full-contribution subset, NOT a claim that these actions are disallowed or fixed on. The R=empty family over all deficient cuts is sufficient for binary feasibility. For fractional y it strengthens the relaxation but need not make it integral.

For valid rows H y >= b, any nonnegative rational lambda with H^T lambda <= w componentwise proves w^T y >= lambda^T b. Integral objective permits ceiling. This helper uses a restricted dual (no upper-bound or compatibility dual terms); it can be loose. If separately certified rows are supported on disjoint sets of actions B_i, each subobjective w[B_i]^T y[B_i] is integral and bounded below by its separate certificate L_i. Summing ceil(L_i) gives a valid global integer bound (uncovered weights are nonnegative). Check each positive-multiplier row has zero coefficient outside its block. Even if constraints couple blocks the lower bound remains valid; independent optimization or summing upper bounds would require more. If an action repairs both blocks, naive addition may be invalid. A serial two-cut network with one action increasing both capacities by one has optimum one, not two.

### Exact bounded algorithm and certificate

Enumerate permitted action subsets sorted by increasing weight (ties by bitmask in input action order). Before each flow solve, reject plans violating any retained clipped deficit row. At a failed max-flow test the residual source reachable set is an s-t cut with capacity below D. Its deficit inequality excludes the current plan and every plan violating the same necessary condition. Continue until a feasible plan or all plans are excluded. Because all earlier lower-weight plans have been excluded by valid cuts, the first feasible plan is optimal. Infeasibility is only for the declared menu, compatibility and exact network. No assumption of monotone permitted plan sets: prerequisites/forbidden pairs are evaluated for each subset.

A certificate contains the model fingerprint, status, retained cut source-side sets, and (for optimum) selected actions, objective and an integral feasible flow of value exactly D. The verifier recomputes cut coefficients, capacity and flow conservation, and independently enumerates all permitted cheaper plans, or all permitted plans for infeasibility, requiring each to violate at least one retained cut. It does not call max-flow. It checks the actual bound, not search statistics. Certificate replay is exponential in number of actions; it is not a succinct general integer-programming proof format. A separate rational lower bound matching a witness can be simpler.

## CLI contract

Python 3 stdlib only. Run `python -B scripts/repair_cuts.py MODEL.json` to emit JSON. Run with `--verify ANSWER.json` to replay; exit 0 on a valid certificate, 2 on invalid. Run with `--dual TERMS.json` or `--block-dual BLOCKS.json` to check a supplied certificate. Do not interpret a rejected certificate as proof of a false theorem or infeasibility. The supplied model remains authoritative; fingerprint binds canonical JSON values and array order, not the source file's raw byte identity. Do not treat search counters as certified. Reject duplicate JSON keys at file intake; integer fields exclude booleans and floating point. The explicit limits are 64 nodes, 256 arcs, 16 binary actions, 256 pairs per compatibility field and nonnegative integer fields <=10^12. Weight >=1. Self-loops are excluded; parallel and antiparallel arcs have distinct IDs. Output flow is keyed by original arc IDs. Enumeration may still be expensive; no background execution or unlimited-size guarantee.

Model object required fields:

- `nodes`: unique string IDs; `source`, `sink`: distinct IDs in nodes.
- `demand`: nonnegative integer.
- `edges`: list of objects `id`, `u`, `v`, `capacity` (base nonnegative integer).
- `actions`: list of `id`, `weight`, `increments` (map existing edge ID to nonnegative integer); a zero-base edge can represent initially unavailable eligibility.
- Optional `forbidden_pairs`: pairs [a,b] cannot both be selected. Optional `requires`: [a,b] means selecting a requires selecting b. No omitted extra constraints.

Dual terms: list of `{"side":["s",...], "excluded":["a",...], "multiplier":"1/3"}` (rational string, nonnegative). The residual row must have positive deficit. `excluded` is the hypothetical R subset above. Block dual: list of `{"actions":[...],"terms":[...]}` with disjoint action sets. Every positive-multiplier row must be supported inside the declared block. The tool verifies supplied bounds, does not optimize multipliers. If a dual sum equals a feasible witness objective, that equality is a certificate; otherwise report the gap, do not force a conclusion. See `examples/` for executable instances, including an ordinary dual gap closed by disjoint rounding.

## Match the model to the real problem

A one-time unit task assignment to one eligible resource with integer capacity has a faithful flow encoding: s->task capacity 1; task->eligible resource capacity 1; resource->t capacity; D=number of tasks. Capacity and eligibility upgrades can be additive. Full flow corresponds to one assignment per task. An exam requiring a room AND an instructor simultaneously, a duration spanning slots, two commodities with fixed destinations, all-different constraints over unrelated variables, sequencing, deadlines, or nonadditive upgrade effects are NOT automatically captured. Respect original domain-native validation. If selected actions alter protected constraints, the result is a proposal for a changed problem, not a solution to the original. All-actions relaxation infeasible implies every allowed plan infeasible for this monotone capacity model, but feasible under all-actions does not prove any allowed plan feasible (e.g. forbidden pair).

For general explicit relaxable constraints and a complete feasibility oracle, monotone deletion repair is equivalent to hitting all infeasible cores: every unhit core survives removal; conversely if the residual set is infeasible, it itself contains a finite infeasible core. A protected-only core blocks all authorized deletions. Minimal core, minimum-cardinality core, minimum repair, and cause are different notions. If feasibility is unknown or modifications replace/add constraints, derive a valid conditional certificate instead of assuming this equivalence.

## Sources and limits

Established mathematical components, not claimed new theorems: Ford and Fulkerson, *Maximal Flow Through a Network* (1956), DOI 10.4153/CJM-1956-045-5; Benders, *Partitioning procedures for solving mixed-variables programming problems* (1962), DOI 10.1007/BF01386316; Hooker and Ottosson, *Logic-based Benders decomposition* (2003), DOI 10.1007/s10107-003-0375-9; Carr, Fleischer, Leung and Phillips, *Strengthening integrality gaps for capacitated network design and covering problems* (SODA 2000), https://www.sandia.gov/research/publications/details/strengthening-integrality-gaps-for-capacitated-network-design-and-covering-2000-01-01/. See also modern use of residual KC inequalities https://drops.dagstuhl.de/storage/00lipics/lipics-vol334-icalp2025/html/LIPIcs.ICALP.2025.20/LIPIcs.ICALP.2025.20.html . These source anchors support mathematical operations; the bounded helper is a locally tested application, not evidence of improved GPT reasoning, global novelty, or real-world safety.

## Local development discrepancy (not general solver evaluation)

On one exposed synthetic four-task assignment, a monolithic SciPy 1.17.0 MILP with binary upgrades reported objective 2 with presolve enabled. A verified zero-upgrade assignment satisfied the actual MILP matrix, and all weights were nonnegative. Disabling presolve on the same matrix returned zero. The initial and diagnostic runs are retained in the separate research package. Do not silently disable presolve or claim an internal root cause on every problem. Prefer explicit primal witnesses and independently valid bounds where consequences matter.
