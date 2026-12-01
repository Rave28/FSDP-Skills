# Sharp target inference with one shared aggregate measurement

## Use when a shared constraint changes the answer

The existing affine helper optimizes over a box. The existing linear helper uses an unrestricted linear space. Neither accepts a box intersected with a measurement band. When a single measured balance couples bounded latent components, use the optional exact helper `scripts/aggregate_target.py --input input.json` rather than independent marginal subtraction or unrestricted row-space reasoning. Prefer a direct bound if it is already obvious. For extra joint constraints, nonaffine targets, integer states or unknown coefficients, use an appropriate different model; do not silently discard those constraints and call the answer sharp.

## Exact contract

Input: `bounds` maps 1..128 distinct variable names to inclusive rational pairs; `measurement` contains `coeffs` and an inclusive `interval` [L,U]; `target` contains `coeffs` and `intercept`. Omitted coefficients mean zero. Rational numbers are integers or exact rational strings, not floats or booleans. The same variable names denote the same latent quantities. Assume the continuous box and the one band are the entire feasible set; a band from a real instrument requires separately justified coverage and timing.

The compatible set is C = {x : l_i <= x_i <= u_i, L <= a*x <= U}. The scalar target is T(x) = b + c*x. For a paired comparison, specify T as the affine advantage of one feasible action over another evaluated on the same x. Output either INCONSISTENT_DATA (no target certificate) or TARGET_IDENTIFIED/TARGET_BOUNDED with exact attained endpoints and sign. ZERO, POSITIVE, NEGATIVE, NONNEGATIVE, NONPOSITIVE and MIXED distinguish ties from strict margins. No universal preference follows from an inconsistent set.

## Construction and proof

First compute the attainable measurement interval [A,B] on the box by selecting the sign-appropriate endpoints. Nonemptiness is exactly max(L,A) <= min(U,B), because the image of a convex box under a linear map is an interval. For each sign s in {-1,+1}, maximize s*T. For nonzero a_i let z_i be the measured increment from the endpoint minimizing a_i*x_i. Thus 0 <= z_i <= w_i = abs(a_i)(u_i-l_i), x_i = x_i^min + z_i/a_i, and the band constrains sum(z_i). The marginal objective slope in z_i is r_i = s*c_i/a_i. Variables with a_i=0 are optimized independently for this oriented objective. Fixed variables have no increment.

For a fixed sum z, allocate increments greedily by decreasing r_i. Transferring an available increment from a lower slope to a higher slope cannot decrease the objective; repeated exchanges yield the greedy allocation. The resulting value as a function of the total is piecewise linear concave with slopes r_i in descending order. An unconstrained maximizing total fills all strictly positive slopes and none of the others; clip that total to the feasible band. This constructs an attainable maximizing state. Repeat for the other sign. By convexity, interpolating the two endpoint states attains every target value between them.

An independently checkable upper certificate for s*T is, for every rational lambda,

    D_s(lambda) = s*b + lambda*(U if lambda >= 0 else L)
                  + sum_i max((s*c_i-lambda*a_i)*l_i,
                              (s*c_i-lambda*a_i)*u_i).

Indeed s*T = s*b + lambda*a*x + sum_i (s*c_i-lambda*a_i)*x_i. Bound the first term with the correct band endpoint, the others with the box endpoints. At a greedy optimum a supporting lambda exists: zero when an unconstrained optimum is feasible, otherwise the active marginal slope at the constrained total (choose an adjacent slope at a breakpoint). If the constrained total is the endpoint of the physically possible interval, take the extreme relevant slope, or zero if appropriate. For an all-fixed or zero-coefficient measurement, lambda=0 suffices. This lambda belongs to the set of zero and active r_i values; the helper evaluates the exact dual formula over these candidates and checks equality with the primal witness. For s=-1 the certified upper bound on -T negates to a lower bound on T. Verify both the witness's feasibility and certificate equality before transferring results.

## Worked construction: decision without state reconstruction

Let x1,x2 in [0,4], z in [0,1]; only x1+x2+z in [8-e,8+e] is observed, where e>=0 is a justified hard absolute error. The target S=x1+x2 is needed, not the individual components. The exact interval is

    max(0,7-e) <= S <= 8.

The lower bound follows from S+z>=8-e and z<=1; the upper from x1,x2<=4. For e<=7, S=7-e is attainable with z=1 and an admissible split of S; for e>=7 choose S=0,z=1. The upper is attained by x1=x2=4,z=0 for every e. Therefore S>13/2 is guaranteed if and only if e<1/2. At e=1/2, S=13/2 is attainable (x1=4,x2=5/2,z=1), so the strict decision fails. This is a derived precision requirement, not a measurement design or a claim about an actual sensor.

At e=1/5, S in [34/5,8]. The two states (4,14/5,1) and (4,4,0) attain both endpoints; S>13/2 holds although S itself and the individual state are not identified. Independent interval subtraction over [0,4] components would fail to use the observed aggregate. This example uses arbitrary units, not field data or a calibrated instrument.

A separate saturation example: x1,x2,z in [0,1] with x1+x2=0. The target x1 is exactly zero, but z remains arbitrary. The unrestricted row-space test alone would not identify x1. The side constraints and observed value change the answer. Do not generalize this to every observation or claim full state recovery.

## Verification and boundary

The test oracle independently enumerates box vertices and intersections of each band boundary with box edges: a vertex of a box clipped by one slab is a retained corner or has all but at most one coordinate at a box endpoint. Tests cover signed coefficients, zero-measurement and fixed coordinates, exact/inexact bands, ties, infeasibility, sparse coefficients, rational inputs, malformed inputs and the precision threshold. This is a finite software verification of the stated construction; the algebra above supplies the general proof. No statistical independence, inferred calibration, additional constraints, physical safety, actual interventions or measured model benefit are established. If a decision remains ambiguous, preserve the endpoint states and route a new observation design to the appropriate specialist only if useful.
