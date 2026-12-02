# Exact discrete output-feedback contract

Input JSON: `A` n by n, `B` n-vector, `C` n-vector, `poles` and `observer_poles` n rational real roots strictly inside the unit disk. All numerical inputs are integers or rational strings. n=1..4, SISO, no direct feedthrough. Optional scalar `reference`; absent means origin reference. Optional `tube` has `initial_radius` (2n independent nonnegative bounds on initial deviation x-x* and error x-hat_x), `noise_radius` (n+1 independent nonnegative bounds for process noise w and scalar measurement noise v), `max_block` (1..64, default 32), and `input_limit` (nonnegative scalar symmetric absolute bound). There is no actuator delay and command is computed from current estimator before the observer update using y_k. Unknown or changing model parameters are not in this box. Only the listed root and tube fields are accepted; unsupported delay, feedthrough, coupled disturbance and actuator-bound fields are rejected instead of silently certifying the default model.

## Construction and certificate

Controllability matrix W=[B,AB,...,A^(n-1)B]. For monic target p, K=e_n^T W^-1 p(A). L is the transpose of the dual feedback on (A^T,C^T). Verify characteristic polynomials of F=A-BK, E=A-LC. Rank-deficient cases are outside the arbitrary-pole constructor; they may be stabilizable/detectable. Solve (I-A)x*-Bu*=0, Cx*=r, requiring a unique solution for this helper. With e=x-hat_x and z=[x-x*;e],

```
z_next = M z + G d
M = [[F,BK],[0,E]]
G = [[I,0],[I,-L]]
d = [w;v]
u = u* + U z, U=[-K,K]
```

For m with h=||M^m||inf<1, define c_m=sum_{i=0}^{m-1}|M^i G| r_d. Let alpha=max(||r_initial||inf, ||c_m||inf/(1-h)). Then ||z_{km}||inf<=alpha by induction, since the propagated box has radius at most h alpha + ||c_m||inf. For j=0,...,m-1, coordinate radii are alpha |M^j|1+sum_{i<j}|M^i G|r_d. The exact support of the phase-wise relaxed box-plus-disturbance image for input U is alpha |U M^j|1+sum_{i<j}|U M^i G|r_d. Take the maximum over phases plus |u*|. The input certificate is sufficient; it can be conservative because block-boundary correlations are discarded. In particular `BOUND_EXCEEDS_LIMIT_NOT_INFEASIBILITY` means the sufficient certificate did not establish the limit, not that no feasible controller or even no feasible trajectory exists. `NO_CERTIFICATE_WITHIN_BLOCK_LIMIT` means only the declared search failed. `CERTIFIED_UNSATURATED_LINEAR_TUBE` without input limit certifies the unconstrained linear law's bounds, not an unknown physical actuator.

## Examples and transfer

- Double integrator A=[[1,1],[0,1]], B=[0,1], C=[1,0]: repeated poles 1/2 give K=[1/4,1]; observer roots 1/4 give L=[3/2,9/16]. Reference 2 has state (2,0), input 0. These are exact design witnesses, not sampled hardware tuning results.
- Scalar integrator, initial deviation and estimation-error radii 1/10, both disturbance radii 1/100, controller pole 1/2, observer pole 1/4: m=2, h=5/8, alpha=1/10, command bound 1/10. Input limit 1/5 is proved under this model. A larger initial box can make the same stable design uncertified.
- Do not replace the actual digital timing with a continuous observer or conflate process noise and two independent copies of it. The common noise in state/error is carried in G, including when computing the command support. If the uncertainty set has cross-time constraints this rectangular construction can be conservative; if disturbances exceed the admitted box, it does not apply.

Methods are classical exact pole assignment, observer separation and induced-norm/robust reachability arguments. Use the displayed derivation, not an assertion of novelty or a claim of empirical control quality. Run `python -B -m unittest discover -s tests -v` for local checks.
