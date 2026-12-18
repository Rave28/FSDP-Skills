# Invariant-first inference from shared incomplete histories

## Trigger and scope

Use when several unresolved individual states share constraints and the requested target may be identified without recovering them. Examples: historical decisions under changing rules, aggregate classification drift, partial allocation records, and conserved stocks. Do not force this operation on independent cases, routine facts, or when the direct answer suffices. Use actual same-population, same-definition, same-time relationships; do not invent a conservation law across mismatched cohorts, revisions or units.

## Feasible worlds and direct invariant search

Represent complete jointly feasible histories, not a Cartesian product of independent marginal possibilities unless justified. Include known labels, shared version relationships, counts, allowed assignments and relevant observation error. Establish nonemptiness. If source claims conflict, retain the inconsistency; reason separately under justified alternative source regimes, including neither source being true when that remains possible. Do not silently take their union as a trusted disjunction. Distinguish exact feasible sets, sound outer bounds and illustrative inner witnesses. An empty set cannot establish a universal claim.

Try a balance identity, conserved linear combination, or algebraic cancellation before enumeration or inversion. Evaluate the actual target across compatible worlds. For finite worlds, the attainable target values are more informative than their enclosing interval when there are gaps. A unique aggregate value does not identify its contributors. To compare actions use paired loss or gain in each world. Check whether one feasible action is optimal in all worlds (ties allowed), not whether the individually optimal label is unique. Distinguish pointwise preference from a positive uniform margin. State any objective change explicitly.

## Exact classification balances

For one finite matched population of n records, suppose each has one observed and one correct class, with aligned class definitions. Let a_j be the observed count and k_j the correct count for class j, and d_j the count correctly in j. Then FP_j = a_j-d_j, FN_j = k_j-d_j, and

    FP_j - FN_j = a_j - k_j.

This holds with extra assignment constraints too, provided the margins are valid. It identifies net discrepancy, not FP_j, FN_j separately or the cause of any error. For two classes write a,k for observed/correct positive counts. With x correct positives, total errors E=a+k-2x; false positives minus false negatives equals a-k. In the absence of individual assignment restrictions, x ranges over every integer from max(0,a+k-n) to min(a,k), hence

    abs(a-k) <= E <= min(a+k, 2*n-a-k),
    E congruent to a+k modulo 2.

Every integer in these bounds with that parity is attainable. Example n=6,a=3,k=2: E is 1,3,5; no individual is identified. For m classes with unrestricted assignment, the exact minimum total errors is

    E_min = n - sum_j min(a_j,k_j) = (1/2) sum_j abs(a_j-k_j).

Match the common counts, then send surplus rows to deficit columns. The exact maximum is

    E_max = n - max(0, max_j(a_j+k_j-n)).

Proof: create an off-diagonal bipartite graph of observed records and true-label slots; an observed record connects to every slot outside its class. For a nonempty subset of records from a single class j the neighbor count is n-k_j; subsets from at least two classes have all n slots as neighbors. The maximum matching deficiency (Hall's theorem) is therefore max(0,max_j(a_j+k_j-n)). Complete a maximum off-diagonal matching with the remaining records and slots; the unmatched pairs must be diagonal, or another off-diagonal edge would increase the matching. The bounds require unrestricted assignment with valid integer margins. When extra constraints exist, these remain outer bounds but need not be sharp; use the actual feasible assignment model. The binary parity rule need not generalize to m>2.

A useful broader pattern: for a confusion table M with observed classes as rows and correct classes as columns, a linear score with coefficient w_ij = r_i+c_j is determined by the margins, since sum_ij w_ij M_ij = sum_i r_i a_i + sum_j c_j k_j. A feasible integer 2-by-2 exchange preserving margins but changing the score is a counterexample to identification. Do not assert nonidentification from a formally possible exchange that violates nonnegativity, support or extra constraints.

## Decisions and counterexamples

For binary decisions, if reviewing one whole action group has equal feasibility and corrects every error in it, the group with more errors is identified by the sign of a-k. A tie permits either. This is a count objective, not a guarantee about interventions, diagnostic causes, unequal severities, partial sampling or different review success rates. If costs, effects, or objective weights matter, explicitly compare actual paired outcomes instead.

Multiclass net discrepancies do not generally determine a review ranking. With observed margins (4,4,4) and true margins (2,5,5), the following two confusion tables are feasible (rows observed, columns true):

    [[2,1,1], [0,0,4], [0,4,0]]   row error counts (2,4,4)
    [[0,1,3], [0,4,0], [2,0,2]]   row error counts (4,0,2)

A/B review preference reverses despite identical margins. Extra forbidden assignments may narrow or invalidate these worlds. A real corrective action needs a justified objective and causal/operational assumptions; a historical count alone cannot establish training effectiveness.

## Evidence boundary

These are mathematical development examples, not independent model-performance trials or claims of novelty. If the premise is unsupported, report the conditional consequence and the observation needed. Reuse existing exact finite or linear helpers only within their declared contracts; neither the unconstrained linear helper nor the affine-box helper enforces arbitrary joint integer assignment constraints. Prefer a direct derivation or a properly scoped constraint model.

## Separator-preserving relational composition

Generalize complementary constraint completion: let each admitted source supply a finite relation R_i (set of exact allowed tuples) on a declared bag of variable identities B_i. The compatible worlds are the natural join of all R_i, not the product of their target projections. If admissions are partial samples rather than complete allowed relations, the result is not a sound universal inference unless an additional justified covering contract applies.

Provide a tree of the bags satisfying the running-intersection property: for each variable, the bags containing it induce a connected subtree. Adjacent bags share their full intersection, and distinct child subtrees can share only variables in their parent. Assign each weighted variable to its first root-to-leaf owner and evaluate its integer weight exactly once. For each allowed parent row, retrieve each child's message at its matching separator tuple. A missing message excludes that row. Multiply feasible completion counts across children and add their extrema to the local score; then sum counts and optimize endpoints over rows with the same upward separator tuple. Retain the corresponding assignments for both extrema. At the root the separator is empty. Induction over the tree proves exact counts and attainable extrema: conditional on a row, child completions share no unbound variable, and each complete assignment determines exactly one row per bag. Counts are counts of distinct assignments, not probabilities. Only identical separator tuples can be combined; an empty join is inconsistency, not identification. The endpoints need not fill an integer interval.

Example: source A allows (x,h) in {(0,0),(1,1)}; source B allows (h,y) in the same relation. Independently each target variable ranges from 0 to 1. Joining on h proves x-y=0 for both compatible worlds; no value for x or y individually is determined. If h in the two sources is a different identity, disjoint times, or incompatible semantics, this conclusion is unsupported. A triangle of equality/equality/inequality constraints is inconsistent even when every adjacent pair of relations appears compatible; a path of the three bags fails running intersection and is rejected, not solved by this helper.

Input contract: JSON object with `bags` (nonempty array of objects with `id`, `parent` (null for the single root), `variables` (distinct strings), `rows` (distinct aligned arrays of strings)) and `weights` (variable -> value-string -> integer score; omitted variables contribute zero). Every represented row value of a weighted variable must have a score. Extra weights for unused values do not create worlds. A zero-row relation makes the join empty; an empty-variable bag may contain the single empty row or no rows. Example:

```json
{"bags":[
  {"id":"A","parent":null,"variables":["x","h"],"rows":[["0","0"],["1","1"]]},
  {"id":"B","parent":"A","variables":["h","y"],"rows":[["0","0"],["1","1"]]}
],"weights":{"x":{"0":0,"1":1},"y":{"0":0,"1":-1}}}
```

Run `python -B scripts/join_tree_target.py --input input.json`. Output: IDENTIFIED or BOUNDED with distinct compatible assignment count, exact min/max and full witnesses; INCONSISTENT_DATA for empty joint set. Invalid trees/rows return INPUT_ERROR in CLI; caps of 128 bags or 20,000 rows give SEARCH_LIMIT, not impossibility. The helper expects a supplied tree; it does not triangulate or optimize the decomposition. Per row it performs child-separator lookup and combines child messages; row width, child degree, witness-copy size, and integer bit length remain relevant. This avoids materializing a global Cartesian product, not an unconditional speed claim. A synthetic 40-variable binary chain has 39 tables of four rows each and 2^40 assignments (target count-of-ones extrema 0 and 40). Local tests compare 512 deterministic seeded relations with full Cartesian enumeration and independently check returned witnesses. Tests and derivation concern only the specified mathematical models, not source truth or live model improvement.
