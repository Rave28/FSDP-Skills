---
name: optimal-transport-and-matching
description: >-
  Construct finite mass couplings, transport plans, assignment matches and sharp dependence bounds when marginal distributions, forbidden pairs or pair-dependent cost change a result. Use for discrete Kantorovich transport, constrained matching, primal-dual transport certificates, Hall mass deficits, sharp linear functional ranges over couplings and transport-sensitive counterfactual bounds. Distinguish a feasible coupling, chosen optimal coupling, actual historical linkage, causal pairing assumptions and sampled population evidence. Not routine geospatial routing, generic LP alone, market incentive design, or inferring individual trajectories from marginal data. Also use for exact target range over couplings conditioned on a shared rational moment band.
---

# Optimal Transport & Matching v1.0

Bind source and destination identities, units, masses, allowed pairs, target cost/functional, whether fractional transport is admissible, and evidence for any coupling restrictions. Equal marginals do not specify a joint distribution. Distinguish transport of physical inventory, statistical coupling, actual matching, and potential-outcome pairing. An optimal coupling is not evidence that nature chose it.

- Construct X>=0 with exact row and column sums and zero forbidden arcs. For a cost C, minimize sum(Cij Xij); certify using potentials u_i+v_j<=Cij on allowed pairs and equality of primal cost and marginal-weighted potential sum. The cost need not be a metric; only call the result Wasserstein distance when the appropriate metric/power and probability assumptions hold. An approximate Sinkhorn plan does not automatically give an exact marginal or optimum certificate.
- When matching is impossible, construct a Hall-type source subset whose total mass exceeds the total mass of all allowed destinations reachable from it in the compatibility graph. Do not infer global infeasibility from an arbitrary greedy assignment failure.
- For a decision functional depending on unknown pairing, optimize it and its negative over the SAME admitted couplings, report both attaining plans and duals. This gives a sharp interval for a scalar linear functional; interior values follow by mixtures. Never combine marginal bounds on several functionals as a jointly feasible tuple. Matching observed before/after cohorts requires a shared population; causal treatment/control pairing additionally needs justified identification of the relevant marginals and target regime.
- Preserve integer/unsplittable constraints and multi-marginal requirements when consequential. Unit masses give assignment witnesses; the fractional model does not solve arbitrary indivisible weighted items. For entropic regularization, continuous support, dynamic paths, barycenters or unbalanced mass, change the model explicitly and establish corresponding bounds.

Read [transport contract](references/contract.md). Run `python -B scripts/transport.py examples/coupling-range.json`, `examples/restricted.json`, or `examples/assignment.json`. The helper returns exact rational small balanced transport, certificate verification, or mass-cut witnesses; no external optimization package needed. Use `python -B -m unittest discover -s tests`.

Optimization & Duality Certificates owns general LP/certification; Collective Constraint Feasibility owns hard shared assignment models; Market Mechanism Discovery owns incentives; this Skill owns coupling-specific construction and target ranges. Return plans and potentials/cut, observed vs assumed pair restrictions, and implications for the original target.

## Optional moment-conditioned coupling (v1.1 candidate)

When a measured or assumed hard band constrains a pairing statistic, do not merely intersect separate scalar ranges. Solve the target over the SAME plan constrained by that moment. Read [moment-conditioned contract](references/conditioned-transport-contract.md), run `python -B scripts/conditioned_transport.py examples/moment-conditioned.json`. Report both attaining plans and the independent moment-extreme certificates when evidence is inconsistent. Distinguish impossible marginals, impossible moment band and unresolved support-search limit. This is a bounded exact fractional coupling operation, not statistical coverage or causal linkage.
