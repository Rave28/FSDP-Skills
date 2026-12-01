# Decision-time sufficiency and shared uncertainty

## Timed target, not full reconstruction

Let x be either -1 or +1. A controller must choose u in {-1,+1} by time 1, and wants x+u=0. A sensor reports the exact sign of x only at time 2. The eventual observation determines the state, but the controller has the same decision-time history in both worlds. A common u cannot satisfy both: u=+1 succeeds for x=-1 and fails for x=+1; u=-1 reverses the outcomes. Exact sign available before time 1 permits u=-x. Delaying the decision is another design only if the deadline and state dynamics allow it. This is an exact conditional example, not field sensor evidence.

## Common world versus independent extrema

For alternatives a and b, define D(w)=U(a,H(a,w))-U(b,H(b,w)), where w denotes a justified common exogenous world and H includes the policy-dependent history. Strict robust preference requires inf D(w)>0 for a uniform positive margin; pointwise strict preference without a uniform margin requires D(w)>0 in every world. These differ on noncompact sets. A valid positive/negative witness has the same admissible w in both histories. Marginal outcome ranges alone do not establish paired regret or dominance. Do not assume a common disturbance if action changes its generating mechanism; specify what is exogenous and model the induced effects separately.

Use timing or paired-world reasoning only when relevant to the target. The bundled fixed-subset, affine-box and unconstrained-linear helpers retain their original contracts; none implements the general adaptive/dynamic case. A source-vintage determination, causal-effect study or operational permission remains its own specialist task.
