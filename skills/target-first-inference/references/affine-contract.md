# Exact shared-nuisance action comparison

Input JSON example:

```json
{"bounds":{"k":["-3/2","3/2"]},"actions":[{"id":"a1","intercept":103,"coeffs":{"k":1}},{"id":"a3","intercept":107,"coeffs":{"k":3}}],"objective":"maximize"}
```

For each action `a`, the score is `Y_a(x)=intercept_a + sum(c_{a,j} x_j)` where all `x_j` belong to the **same rectangular** feasible set. To encode independent disturbances use distinct IDs for them (e.g., `k_a`, `k_b`). The script computes the exact minimum/maximum of `Y_a - Y_b` over that common box, after optionally reversing sign for minimization. A strict winner must have positive minimum difference against **each** competing action, not merely a higher marginal upper or lower bound. Empty/nonrectangular/correlated feasible sets, nonlinear actions, decision-dependent shocks, causal identification, bounded sensor calibration, dynamic actions, reachable states, and stochastic utility are out of scope.

Positive result under the supplied assumptions: `a3-a1 = 4+2k in [1,7]`, even though `Y_a1` and `Y_a3` overlap. Negative control with independent `k1,k3` gives `a3-a1 in [-2,10]`, so no strict guarantee. Using the same variable ID is a substantive **modeling assumption**; the script cannot prove it from observed data. Avoid presenting a `NO_UNIVERSAL_STRICT_WINNER` result as proving that no useful partial decision rule exists.
