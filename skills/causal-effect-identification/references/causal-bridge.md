# Construct the missing causal evidence instead of requesting more of the same data

## Monotone IV stratum decomposition

Use the binary independent-instrument, exclusion, consistency and no-interference model from response-types.md, adding D(1)>=D(0). Denote exact observed conditional cell probabilities by p_z(d,y). Under this monotonicity there are three response strata: never-takers N=(0,0), always-takers A=(1,1), compliers C=(0,1). Write n=P(N), a=P(A), c=P(C), with n+a+c=1.

The unnormalized observed outcome marginals are:

- N's Y(0): p_1(0,y); n=sum_y p_1(0,y).
- A's Y(1): p_0(1,y); a=sum_y p_0(1,y).
- C's Y(0): p_0(0,y)-p_1(0,y).
- C's Y(1): p_1(1,y)-p_0(1,y).

The last two vectors must be nonnegative and have the same mass c. This is necessary and sufficient for compatibility: for each stratum with mass m>0, any two nonnegative marginals of that mass can be jointly coupled by weights w(y0,y1)=m0[y0]*m1[y1]/m. For zero mass use all zero weights. No assumption of actual conditional independence is needed; the product is a constructive witness of feasibility, not a claim about the true joint response type. Arbitrary couplings remain admissible.

Define the two missing conditional means u=E[Y(1)|N] and v=E[Y(0)|A] on nonempty strata. Let

    K = Delta_Y + p_0(1,1) - p_1(0,1).

The complier contribution to ATE is Delta_Y by the instrument argument, even when c=0. Hence

    ATE = K + n*u - a*v.

If a stratum is empty its term is zero and its conditional mean undefined. With only 0<=u,v<=1, sharp ATE is [K-a,K+n]. For additional valid independent interval constraints u in [uL,uU], v in [vL,vU], sharp ATE is

    [K+n*uL-a*vU, K+n*uU-a*vL].

Here independence means rectangular admissibility of the two unknown means, not random independence of their estimators. For both endpoints use the product-coupling construction above with the corresponding missing marginals; this proves attainability while preserving every given arm cell. Mixtures give intermediate values. If extra evidence constrains u,v jointly (or constrains another response-type property), solve that joint feasible set instead of claiming this rectangular bound is sharp.

**Width law:** W=n*(uU-uL)+a*(vU-vL). Reducing one missing mean's interval width by delta reduces ATE ambiguity by that stratum mass times delta, with other constraints fixed. This identifies which missing information affects the target. Sign and threshold decisions depend on the endpoints, not merely on width. For strictly positive ATE need K+n*uL-a*vU>0; for strictly negative ATE need K+n*uU-a*vL<0. Equality at zero cannot certify a strict sign. For n>0, a target of ATE>t requires uL>(t-K+a*vU)/n when the other endpoint is held fixed. If that threshold lies at or above 1, no such u bound alone suffices. A prospective measurement may resolve a target only for certain outcomes, so do not promise that it will always succeed.

## Worked example: positive LATE can hide a negative ATE

Arm cell order is (D,Y)=(0,0),(0,1),(1,0),(1,1). Consider exact synthetic laws:

    Z=0 : (0.5,0.2,0.2,0.1)
    Z=1 : (0.1,0.2,0.4,0.3)

Then n=a=0.3,c=0.4, Delta_Y=0.2, LATE=0.5 and K=0.1. Without other evidence, ATE=0.1+0.3*u-0.3*v lies in [-0.2,0.4]. Two different populations with u=0,v=1 and u=1,v=0 have precisely these same observed arm tables, but ATE -0.2 and +0.4 respectively. Each is realizable with the stratum couplings. This is genuine nonidentifiability even with exact infinite-sample arm laws.

Suppose valid extra evidence establishes u=1 in the original never-taker stratum. ATE then lies in [0.1,0.4] regardless of the still-unknown v. Exact u is unnecessary: uL>2/3 suffices for strict positivity. If instead uL=3/4 and uU=1 and v in [1/4,1/2], the sharp interval is [7/40,13/40]. If both missing means are known, ATE is point identified even though individual response types and proportion harmed may remain unresolved.

## From the mathematical bridge to a feasible experiment

Under monotonicity and independent assignment, D=0 in the Z=1 arm selects only never-takers; D=1 in Z=0 selects only always-takers. It is therefore possible in a suitable repeatable engineering setting to prepare or sample this corresponding stratum, apply the opposite treatment, and estimate its missing mean. That is a *candidate* acquisition design. A sequential override can change the potential outcome (carryover, refusal, learning, irreversible exposure, outcome timing, mechanism or eligibility). A stratum observed after a first action may not support the original one-shot intervention. Admit the new evidence only with a justified stable mechanism, preparation, target-population and intervention-version bridge, comparable outcome horizon, selection/assignment support, and required safety/ethical authority. If no such intervention is lawful or feasible, maintain the original bounds or find a different valid bridge. Do not advise forced treatment of a person.

Example physical interpretation: a population of resettable test modules receives an independent enable/disable command, D denotes whether an optional actuator is applied and Y is passing a fixed test. If some modules never apply it and a safe external fixture can apply the identical actuator after a validated reset, a randomized or complete reference measurement of those modules under the fixture might estimate u. Check that the fixture does not add a new physical path and that reset reproduces the original target conditions. This is a designed experiment, not one conducted here. Estimates of u and v require sampling/measurement uncertainty; using confidence intervals as population constraints requires a jointly valid confidence construction, not merely plugging in sample means. Unknown support or nonrandom selection can invalidate the bridge. Do not confuse a small remaining population-identification interval with precise empirical estimates.
