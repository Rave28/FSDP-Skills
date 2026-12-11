# Shared-scalar winner property

Use this optional route only when the receiver needs a deterministic optimum's identity or a known property and every admitted candidate is feasible throughout one shared scalar interval [L,U]. Exact affine scores f_i(x)=a_i*x+b_i and stable ascending integer IDs are required for the companion algorithm. Admit the complete menu, exact scores, labels, source revision, evaluator, nonempty compatible scalar domain, and tie semantics independently. Never infer those facts from a digest or from this reference. If the target is simply a known point, a direct argmin suffices.

## Direct exact reasoning

For candidate i to win, solve simultaneously over the SAME x:

    (a_i-a_j)*x <= b_j-b_i  for j>i
    (a_i-a_j)*x <  b_j-b_i  for j<i.

Include the actual domain constraints and track open endpoints. Zero coefficients require checking the constant inequality. A nonempty feasible interval (including an admissible singleton) gives an attaining x and a possible deterministic winner. Otherwise exclude that candidate only for this contract. Take the image of all possible winner IDs through the known property map. A singleton property identifies the requested property, without identifying the row; more than one property is ambiguity when each has an actual jointly admissible witness. This is an exact direct method for the full rational-bounded real interval. A containing interval gives only an outer cover for a smaller nonconvex domain or additional hidden constraints; mixed labels then require an actual counterworld. An empty compatible universe is inconsistency, not a successful certificate.

## Optional reuse across Skills

For repeated interval queries use Algorithmic Design & Complexity's optional `scripts/common_scalar_frontier.py` and `references/common-scalar-winner-frontier.md` when that owner and its exact resources are independently accessible. That Skill owns the lower-envelope construction, tie-point cells, `compile_frontier`, `verify_cells`, `query`, `direct_at` and `direct_intervals`. Do not copy the implementation into this Skill or require a cross-Skill Python import. The direct inequalities above are a complete fallback. The companion API uses stable integer IDs and nonempty string labels; the legacy `winner_property.py` uses ordered string IDs and integer intervals, so do not silently convert IDs or tie rules. Query only a verified current compiled object within the original domain and with independently admitted complete source/evaluator/contract pins. Check each returned witness against the actual receiver domain and label map. A result supplies possible IDs/properties and one scalar witness per ID, not exact raw records or scores for other queries. If source, objective, feasible menu, label map, tie semantics or domain expansion changes, recompile or prove a fresh valid projection; mere matching names do not authorize reuse. The existing `possible-winner-property.md` remains useful as a conservative outer cover when only sound marginal bounds are available.

## Contrasts

- f_0=4x, f_1=4x+1 on [0,1], with different labels: the marginal intervals [0,4] and [1,5] overlap; the exact shared model always selects 0. No ambiguity witness for 1 exists.
- f_0=10x, f_1=10(1-x), f_2=4. With the same label A for 0 and 1 and B for 2, the endpoint-only answer A is wrong on the full interval, but valid on the actual two-point domain {0,1}. Preserve the domain distinction. With f_1=2x, f_2=2-2x, f_0=1, candidate 0 wins only at x=1/2; do not discard singleton tie cells.
- For several candidates whose exact possible IDs all have label repair, the repair property is identified in this declared score model, not an actual engineering diagnosis or authorization to repair. When a target needs an outcome-conditioned set of minimal measurement records, use the separate outcome-conditioned certificates reference; this continuous interval construction does not design a fixed panel or adaptive acquisition policy.

Source: SE-KCAP-01 candidate 1761023c679188db4fc42a7f1bc1d84103608903cd699f03227355111eef8b1b, HXSK 09B3 and 10C, R2 XA-R1. Local two-owner integration retains the old independent-extrema helper unchanged. The companion reference owns the proof and implementation; tests here exercise exact finite contrasts and the typed outcome contract. No model benefit, general multi-variable solver, global novelty or native adoption claim.
