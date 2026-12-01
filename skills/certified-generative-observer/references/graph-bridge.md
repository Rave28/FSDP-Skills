# Worked public example: directed graph abstraction

This is a standard mathematical example, not a new theorem or evidence that a prompting method helps.

## Valid bridge: strongly connected component quotient

Let `G=(V,E)` be a finite directed graph. Put vertices into equivalence classes under mutual directed reachability (strongly connected components, SCCs). Define the condensation `Q` with one node per SCC and an edge `C -> D` when an original edge goes from a vertex of `C` to one of `D`, with `C != D`.

**Concept:** SCC quotient plus its internal reachability witness. Unlike arbitrary grouping, each SCC supplies a path between any two of its vertices.

**Consequence 1 (structural):** `Q` is acyclic. If `Q` had a directed cycle among distinct SCCs, every participating SCC could reach every other, contradicting maximal SCC separation.

**Consequence 2 (exact reachability):** For original vertices `u,v`, `v` is reachable from `u` in `G` if and only if `[v]` is reachable from `[u]` in `Q` (zero-length path allowed). The forward direction maps a concrete path to SCC sequence. For the reverse, choose a concrete edge for every quotient edge; stitch successive boundary endpoints through the internal paths guaranteed by strong connectivity. At the beginning/end stitch from `u` and to `v` within their SCCs. This is an original-domain witness, not merely an abstract path assertion.

The consequences serve different purposes: a DAG-based structural invariant and a reachability-preserving reduction. They share one essential intermediate concept.

## Invalid bridge: arbitrary partition with existential quotient edges

Take original vertices `s,p,q,t` and only the edges `s -> p` and `q -> t`. Group `{p,q}` as one abstract node `M`, leaving `{s}` and `{t}` singleton. The quotient has edges `S -> M -> T`, but the original graph has **no path from `s` to `t`**. The quotient has joined incompatible representatives `p` and `q` without an original path between them.

This shows that an abstract path plus the mapping `alpha` does not itself prove a concrete path. A repair must supply compatibility of representatives (e.g. true SCCs), retain enough state, or explicitly report a spurious abstract witness. Do not silently rename the quotient a sound lift.

## Appropriate invocation

Use the positive case to illustrate sound generation of distinct consequences and the negative case as a scope control. No numerical tests or source claims about model performance are implied.


## Construct a cumulative-state graph for overlapping temporal evidence (optional)

When different observations integrate the same additive quantity over overlapping time windows, represent each boundary time (with the actual entity, units, regime and state identity) by a cumulative potential P_i. An admitted interval total A_ij is the relation P_j-P_i=A_ij, not an independent amount to add to every overlapping report. The original signed increments are x_i=P_i-P_(i-1). This is a change of coordinates, not a physical flow law; require the same additive definition and genuinely aligned endpoints. Recover the effective interval and source vintage separately from report availability. Missing values add no equality. If identity, window, or units are uncertain, maintain the rival mappings and their feasible sets; do not merge solely by a similar name. If physical increments are restricted, retain those constraints in the lift.

For exact totals, add an edge i->j with signed value A_ij and its reverse with negative value. In the unrestricted real signed-increment model:

- Consistency iff every cycle has zero signed sum: assign an arbitrary origin per connected component and propagate edge differences; conflicts show a contradictory cycle. A conflict localizes incompatible claims, not the faulty source.
- After consistency, target P_b-P_a is identified iff a and b lie in the same connected component. Any path gives the total by signed summation. If disconnected, shift the potential of one component by a constant without changing observations; adjacent differences lift to a different admissible target. A physical sign/capacity constraint may invalidate this shift, so recheck it when present.
- Search for an admissible additional measurement connecting the target endpoint components, or a chain of such bridges through other components. A redundant edge can constrain error or reveal inconsistency without adding exact rank. Do not claim a minimum instrument count if offered measurements have coupled feasibility, different availability times or different error laws. At a decision time use only evidence actually delivered by then.

For interval-valued reports l_ij<=P_j-P_i<=u_ij with jointly attainable box errors, replace the equality by directed upper-bound arcs i->j of weight u_ij and j->i of weight -l_ij. Add other admitted difference constraints (e.g. nonnegative adjacent increments by reverse zero-weight arcs). Negative cycle means inconsistency; otherwise the sharp compatible interval for P_b-P_a is [-dist(b,a),dist(a,b)] with absent paths representing infinite bounds. Proof: all path sums bound the endpoint difference. A super-source with zero arcs to every vertex gives a feasible distance potential when no negative cycle exists. For a finite upper bound, set the reachable potentials to distances from a (P_a=0); shift any feasible potentials on the unreachable vertices upward by a sufficiently large constant to satisfy arcs entering the reachable set. No arc leaves the reachable set. This realizes the upper bound; reverse endpoints for the lower bound. If no a->b path exists, shift the unreachable vertices upward without violating inequalities, so the upper bound is unbounded. With convex difference constraints every intermediate finite value is attainable. These are exact original signed-increment lifts for the declared relation, not evidence that every physically possible history follows it.

Example: over boundaries 0,1,2,3, observations P_2-P_0=7 and P_3-P_1=9 leave P_2-P_1 undetermined. A complementary report P_3-P_0=12 connects the two components; the missing overlap equals 7+9-12=4. If the three reports have independent bounded errors of one unit, the sharp overlap interval is [1,7]. A direct observation [3,5] tightens it and a disjoint observation [8,9] makes the combined model inconsistent. Removing any of the three original edges destroys exact identification in the unrestricted model. No individual report reveals the overlap. The proof does not identify a causal mechanism: competing internal flows may have the same net totals. With nonnegative increments, an exact zero total across all subintervals can identify an interior increment even if its endpoints are disconnected in the equality graph. This is why connectivity necessity must not be exported unchanged to a constrained physical domain.

If several totals are calculated from the same noisy cumulative readings, keep the shared primitive errors, not separate freely varying report errors: z_j-z_i from common readings telescopes, and internal endpoint errors cancel on a path. The box-arc representation can then be a sound outer relaxation but its sharpness proof does not apply to the actual correlated model. Similarly nonadditive statistics, changes of entity/account or unrecorded storage/loss may break the bridge. Construct compatible rival histories and use an explicit augmented relation or direct joint solve rather than silently impose additivity. Do not turn an interval reconstruction into a retrospective causal attribution or an as-of forecast without the relevant evidence.

Source inspiration: Awesome AI Apps, pinned commit 147939c6022029d2ea3caf425f46539df034e372, Financial Document OS `backend/app/unsiloed/schemas/accounts.json` (interval endpoints, opening/closing balances and currency), `backend/app/intelligence/normalize.py` (field-level citations), `backend/app/intelligence/anomalies.py` (vendor-only aggregation in vendor_over_contract), Agentfield Finance Research `src/skills.py` (`_df_to_records`, missing values filled with zero). The cumulative-potential and difference-constraint construction is a derived adaptation, not a mechanism executed or established by these apps. Standard prefix-sum and shortest-path mathematics; no global novelty or model-benefit claim. Use only when this reusable representation generates a useful consequence beyond an adequate direct computation.
