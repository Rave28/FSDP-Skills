# Mixed strain/stress control and history-conditioned inverse certificates

## Admitted model

Use `scripts/mixed_control.py` for the same independent parallel scalar elastic-perfectly-plastic elements as `hysteresis.py`, with a nonnegative elastic branch `elastic_k`, `strain0`, 1..32 `elements` (`k`, `yield`, `plastic0`), and 0..200 `steps` (`control`: `strain` or `stress`, `target`: exact integer/rational). Units are consistent stress/strain and energy density; no hidden area/volume conversion. Each step represents a monotone strain segment with the declared endpoint control, not a dynamical load or an unrestricted path search. Initial plastic state must be admissible. Inputs use the existing strict exact parser; derived resolved strain strings must fit its 256-character representation bound, otherwise return INVALID_INPUT with explicit representation reason, not physical infeasibility. No floats or additional unmodeled fields. Unknown state preparation, compliance of actual fixtures, rate/hardening, instability, damage and fracture are separate questions.

## Endpoint inverse theorem

At current strain e with plastic states p_i, admissibility implies that all intervals [p_i-Y_i/k_i,p_i+Y_i/k_i] contain e. For a monotone strain change to f, the exact end stress of branch i is clip(k_i(f-p_i),-Y_i,Y_i). Its new state is f-sigma_i/k_i, equivalently projection of p_i onto [f-Y_i/k_i,f+Y_i/k_i]. Thus the aggregate stress is

    F(f) = k0*f + sum_i clip(k_i*(f-p_i), -Y_i, Y_i).

The inverse uses the sorted union of all 2n breakpoints and exact piecewise-affine interpolation, including the two exterior affine rays. If k0>0, F is continuous, strictly increasing and onto R, so every target stress has exactly one endpoint. Its inverse Lipschitz constant is at most 1/k0 in strain per stress for this fixed starting state. This is a quasistatic uniqueness statement, not dynamical stability.

If k0=0, S=sum_i Y_i is the saturation capacity. The union of the elastic intervals is connected because they share e. Between its extremes, every nonempty open subinterval includes a positive-length part where some element has positive slope. Hence F is strictly increasing in the interior; every target -S<s<S has exactly one endpoint. For s=S, equality of the sum requires every branch at +Y_i and the complete inverse is [max_i(p_i+Y_i/k_i), infinity). For s=-S, it is (-infinity, min_i(p_i-Y_i/k_i)]. For |s|>S the inverse is empty. This includes a repeated command at the already-saturated stress, for which doing nothing is not the only admissible monotone endpoint. Do not infer finite strain, a unique plastic state or actual runaway from that ray. Selecting a point needs an added strain/displacement constraint or constitutive/fixture law.

## Results and verification

Return EXACT_MIXED_HISTORY when every endpoint is uniquely determined or explicitly strain-controlled. Otherwise stop at the first unresolved stress step (zero-based `terminal.step_index`): AMBIGUOUS_STRESS_ENDPOINT gives the exact half-line (null = unbounded side), two distinct admissible endpoint states, stress domain and target; INFEASIBLE_STRESS_ENDPOINT gives the exact capacity obstruction. `completed_steps` counts only resolved steps. The records and totals cover only that prefix, not any arbitrary continuation of an ambiguous state. All energy, dissipation, work and tangent fields reuse the original direct strain-history ledger, with the same reference semantics. No repeated stress-cycle fixed-state claim follows automatically from the prescribed-strain-cycle theorem.

The separate verify request is `{ "mode": "verify", "model": <original model>, "certificate": <entire JSON result> }`. It checks the declared endpoint controls against the candidate strain path, recomputes the direct constitutive states and energy ledger, checks terminal ray/capacity by the theorem and rejects unjustified truncation. It never runs inverse interpolation or chooses an optimum. This is independent of the inverse search, not an independent material model. The tests also enumerate active branch states and solve their affine balances independently, and use independent piecewise stress integration. A certificate verifies the model, not physical realization.

## Examples

With k0=1, k=2, Y=1, p0=e0=0, mixed controls stress 3, stress 0, strain -1, stress 0 give exact strains 2, 1, -1, -1/3 respectively. Two zero-stress endpoints have different plastic strains and displacements. Without the elastic branch, the same single element at target stress +1 has the entire interval [1/2,infinity); stress +2 is infeasible. With branches (k,Y)=(2,1),(1,2), initial p_i=e0=0 and k0=0, target +3 gives [2,infinity), not a uniquely determined strain of 2. Witnesses e=2 and e=5/2 have the same total stress but different plastic states. The complete subsequent history cannot be inferred from the force program alone.
