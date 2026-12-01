# Refine a mechanism by changing its order, not its ingredients

Use when the target depends on a sequence of operations and a genuine opportunity exists to change order without changing the admitted operations or resource constraints. A result from the account's prior research is that order/timing/correlation can carry information or change a scientific mechanism (FSDP032; archived conversation reports 2026-11-11 and 2026-11-25). The local Recursive Scientific Inquiry reference `cumulative-discovery.md` already proves an ordered affine-block identity. The construction below extends that usable relation; it does not assert that the reported historical research was rerun or that this method improves GPT behavior.

1. Keep the objective, admissible operations, causal availability and hard constraints fixed. Compare a local exchange of neighboring operations on the same input; include any downstream propagation of the difference. A rearranged action order must actually be executable. If the target is a peak, transient, uncertainty, or multi-objective criterion, an endpoint contrast may not suffice.
2. Derive the exchange inequality; distinguish pairwise comparisons that depend on the prefix state/suffix from a context-independent ordering key. A universal ordering requires a transitive valid exchange rule and reachable feasible exchanges. When absent, retain local contrast or solve the constrained problem; don't infer global optimality.
3. For any claimed ordering, prove the scope and inspect a negative-transfer case. If direct work already solves the target, skip.

## Exact worked witness

For a fixed list of real scalar affine operations f_i(x)=a_i*x+b_i with 0<=a_i<=1 and arbitrary real b_i, assume every permutation is admissible and the sole objective is minimizing the final scalar endpoint for a fixed initial state. Adjacent order i then j differs from j then i by

    f_j(f_i(x))-f_i(f_j(x)) = (1-a_i)*b_j - (1-a_j)*b_i.

Any suffix of the declared operations multiplies that difference by a nonnegative number. For a_i<1 define k_i=b_i/(1-a_i). For a_i=1, positive b_i has key +infinity, negative b_i has key -infinity; identity (a_i=1,b_i=0) is neutral and can be placed anywhere. Then order by nonincreasing key to minimize the endpoint. The exchange difference is nonpositive in the desired order; adjacent inversion removal terminates in sorted order without increasing the endpoint. Reversing the key order maximizes it. Ties, zero suffix multiplier, and identity need not make the optimum unique. This is an elementary exchange argument, not a claim of a new theorem or a universal scheduling rule.

Example: a drift of +1 followed by a contraction of 1/2 yields 0.5 from zero; reverse order yields 1.0. A more general fixed list with positive and negative drifts and contractions obeys the same sorting rule. But if a deadline forces drift last, the minimizing unconstrained permutation is infeasible; if the objective is the intermediate peak, the proof does not apply. Negative slopes can reverse a downstream inequality. Variable gains, changing disturbances, information timing, or a physical law changed by ordering must be modeled explicitly. No field performance or causal model uplift is established.

For a substantive ongoing inquiry, preserve the ordered map and the exact scope of the exchange argument. For a constrained implementation, consult the existing feasibility or control owner only if it supplies a separate missing operation. This cue belongs to Idea Refine, not a new compulsory specialist.
