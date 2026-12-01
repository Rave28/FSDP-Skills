# Exact uncertainty operators

## Linear contrast and shared errors

Assume y_i=s_i X+b(t_i)+sum_j L_ij z_j+sum_k R_ik eta_k. The signal sensitivities s_i are known. Normalize proposed weights w by w^T s, which must be nonzero. For unrestricted affine drift require sum(w_i)=sum(w_i t_i)=0. With full symmetric bounded primitive box |z_j|<=r_j, worst absolute bounded error due to these factors is sum_j r_j*|w^T L_j|, attained by choosing signs. For centered uncorrelated random factors eta_k with known SD sigma_k, variance is sum_k sigma_k^2*(w^T R_k)^2. These are different uncertainty types; the tool reports them separately. If random variance is zero, the projected centered random contribution vanishes almost surely under the moment assumptions, not necessarily in every logically possible null-probability realization. A hard interval uses the additional condition of zero realized random contribution. For positive variance the tool emits no hard total interval. An unrestricted nuisance moment not canceled makes a finite drift bound impossible from the curvature bound alone.

## Sharp residual from bounded drift curvature

Assume b' is absolutely continuous and |b''(u)|<=M almost everywhere in the acquisition interval. This includes functions with Lipschitz first derivative (C^{1,1}). Taylor's integral representation from t_min=a gives

    b(t)=b(a)+b'(a)(t-a)+integral_a^t (t-u)b''(u)du.

With both affine moments zero,

    sum_i w_i b(t_i) = integral_a^tmax K(u)b''(u)du,
    K(u)=sum_i w_i max(t_i-u,0).

Therefore its worst absolute drift residual is exactly M*integral |K(u)|du over the full declared drift class: choose b''(u)=M*sign(K(u)) almost everywhere to attain the upper bound and its negative for the lower. The extremal function has absolutely continuous derivative; if the class requires a continuous second derivative the same value is a supremum approached by smoothing, not necessarily attained. For a restricted physical class this is an outer bound. K is piecewise linear, so integrate exactly between distinct sample instants: for endpoint absolute values x,y and segment width d, use d*(x+y)/2 for no sign change and d*(x^2+y^2)/(2*(x+y)) for opposite signs. Repeated timestamps are allowed, respecting actual measurement support. The bound is unaffected by arbitrary affine drift; rescaling time by h multiplies the kernel area by h^2. Do not silently use an unverified curvature value.

Example: ABBA substitution at times 0,h,2h,3h with weights (1,-1,-1,1)/2 and sample indicator (1,0,0,1). Sensitivity 1, both moments zero, area h^2, bounded drift contribution M h^2. At h=1, M=.1, readings [10,4,5,13], estimate 7. A common bounded offset of any magnitude cancels. Independent per-read SD .2 gives variance .04, separate from the hard drift component .1. This motivates a smaller spacing h only when the instrument can settle and errors are not worsened. An unknown gain still multiplies the estimated difference. For the sign-changing weights (1,-3,3,-1) at 0,1,2,3, signed second moment also vanishes, but area=1.5; cancellation of quadratic polynomials alone does not cancel all bounded-curvature drift.

## Exact ratio extrema over shared bounded primitives

Let N(z)=n+a^T z, D(z)=d+b^T z with z in a full finite closed box. First compute exact affine ranges. If D can be zero, a finite ratio interval is not guaranteed; do not silently discard such worlds. A strictly negative D can be handled by negating both N and D. For D>0 throughout, extrema of N/D exist. At the minimum r*, min_z(N-r*D)=0. The minimization is coordinate-wise: choose low or high endpoint by the sign of a_i-r*b_i. Likewise max_z(N-rD)=0 at the maximum. The sign pattern changes only at breakpoints a_i/b_i for nonzero b_i. At a breakpoint, tied coordinates do not affect that zero residual; either adjacent interval's endpoint choice gives an extremal ratio. Thus take one trial value per interval between sorted distinct breakpoints (and one outside each extreme), test the min- and max-residual corner for each trial, and take smallest and largest actual ratios. At most 2(k+1) candidate corners for k primitive factors, rather than 2^k; direct implementation evaluates O(k^2) arithmetic operations after sorting. Exact endpoints have box witnesses. Continuity on connected box gives every intermediate value. A restricted dependent set requires its own optimization; merely treating an outer box as exact can overstate attainable ambiguity.

## Robust calibration band under shared curved drift

Let N=w^T y and D=v^T y be observed contrasts, each annihilating affine additive drift. For a contrast q define

    H(q)=sum_j r_j*|q^T L_j| + M*integral |K_q(u)|du.

Use the same bounded factors and bounded-curvature function for both corrected contrasts. If D-H(v)>0, the entire corrected ratio is in [l,u] iff

    N-l*D >= H(w-l*v)
    u*D-N >= H(w-u*v).

This is exact over the unfiltered full product of bounded factor box and C^{1,1} drift class: transform each ratio inequality by its positive denominator, then use exact support. Individual worst margins may occur in different worlds; no joint simultaneous extremizer is asserted. Additional full-record consistency, reference physics or sample constraints can narrow the class; containment is still sufficient, noncontainment may not establish physical failure. The caller must derive that the corrected ratio denotes the intended normalized measurand. This model assumes bounded additive residuals; time-varying multiplicative residuals require additional justified loadings or a different model. No random variance is admitted in this hard check.

For the five-reading reference example with N=6,D=10, per-read radius .1 and additive residual curvature M=.1, denominator interval [9.6,10.4]. The exact check for [23/40,5/8]=[.575,.625] returns lower margin 51/4600 and upper margin 3/200, both positive. This is a guaranteed containing band, not necessarily tight endpoints. The narrower affine-only band [.58,.62] fails the curved-drift check. In contrast, independently projecting N and D yields outer interval [5.65/10.4,6.35/9.6]. This demonstrates why joint support is valuable. For a tolerance design solve the inequalities for sensor radius, reference span or curvature bound; for tighter endpoints use monotone threshold search while maintaining a valid denominator margin.
