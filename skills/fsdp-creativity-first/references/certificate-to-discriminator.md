# From a sharp certificate to a new scientific discriminator

Optional development example for a valid result whose equality witness or slack has a useful secondary consequence. Preserve the original target and premises. Recover a pointwise nonnegative certificate, not just a scalar optimal value; inspect its zero set and quantify its growth away from that set. If meaningful, derive a new observable, stability bound or attainable extension. Keep the new consequence distinct from the original theorem. Direct reasoning may produce exactly the same operation; this is not evidence of method superiority. Do not force a certificate, extremal analysis or another experiment when direct work has already met the goal.

## Worked result: third moments and stability of extremal support

Extend the elementary moment example in [construction-patterns.md](construction-patterns.md). Let a random variable X take values in [0,1]. Its known first two moments are m=E[X] and s=E[X^2]; the new target is t=E[X^3]. Assume exact moments, with 0<m<1 and m^2<=s<=m. At m=0 or m=1 the law is a point mass. Write a=s/m and b=(m-s)/(1-m). Then 0<a<=1 and 0<=b<1.

Nonnegative pointwise certificates are

    g_L(x)=x*(x-a)^2,
    g_U(x)=(1-x)*(x-b)^2.

Taking expectations gives the identities

    E[g_L(X)]=t-s^2/m,
    E[g_U(X)]=s-(m-s)^2/(1-m)-t.

Therefore the exact third-moment interval is

    L=s^2/m <= t <= U=s-(m-s)^2/(1-m).

The lower endpoint is attained by the law on {0,a} assigning probability m/a to a. The upper endpoint is attained by the law on {b,1} assigning probability (m-b)/(1-b) to 1. Both laws have the original m and s; all probabilities are nonnegative. Mixing them preserves the first two moments and attains every intermediate t. Equality forces support on the corresponding zero set, and the known mean fixes the masses. This proves attainability and necessity, not merely a numerical relaxation.

### New consequence from the same proof

Let d_L(x)=min(x,abs(x-a)) and d_U(x)=min(1-x,abs(x-b)). If x<=a/2, (x-a)^2 >= a*x/2, hence g_L(x)>=a*x^2/2. If x>=a/2, g_L(x)>=a*(x-a)^2/2. Thus g_L(x)>=(a/2)*d_L(x)^2 on [0,1]. Reflection x->1-x proves g_U(x)>=(1-b)*d_U(x)^2/2. These pointwise constants are attained at the respective midpoints between the two roots; no global distribution-level optimality of the stability constants is asserted.

Consequently,

    E[d_L(X)^2] <= 2*(t-L)/a,
    E[d_U(X)^2] <= 2*(U-t)/(1-b).

For any delta>0 the probability of being at least delta away from the corresponding support is bounded by the right-hand side divided by delta^2 (and at most 1). This converts near-attainment into a quantitative statement about distribution shape. It does not recover the entire law when the gap is positive. A distribution with these same moments need not be a mixture of the two extremal laws.

For m=1/2 and s=1/3, the lower law has masses 1/4 at 0 and 3/4 at 2/3; the upper law has masses 3/4 at 1/3 and 1/4 at 1. The interval is [2/9,5/18]. If t=2/9+1/180, the mean squared distance to {0,2/3} is at most 1/60. All statements are about a declared exact mathematical model, not data quality, empirical calibration or new global mathematical priority.

### Transfer and failure conditions

The useful general operation is to retain a nonnegative slack identity E[g]=gap and show a pointwise growth inequality g>=c*d(x,Z)^p on the actual domain. This gives a moment-of-distance bound E[d^p]<=gap/c and a tail bound. If c vanishes or the zero set is broader than the desired structure, no such quantitative conclusion follows from that certificate alone. Derive a local bound, another certificate or a different target; never silently change the domain or claim rigidity from near-equality. With uncertain moments, propagate their joint feasible region before using any ratio or gap; exact identification does not imply a stable empirical estimator. If a general operator or certificate problem is the actual bottleneck, use the relevant specialist rather than generalizing this example mechanically.

## Verification and status

The accompanying `scripts/moment_slack.py` uses exact rational arithmetic for the declared formulas and `tests/test_moment_slack.py` checks endpoints, degeneracies, sharp pointwise constants, invalid inputs, mixtures and all 210 six-sample empirical laws on the five-point grid {0,1/4,1/2,3/4,1}. Run `python -B -m unittest discover -s tests -v` from the Skill root if useful. The derivation establishes the continuous-domain inequalities; finite tests are checks of implementation and examples only. This is a fresh exposed development construction, not a fresh isolated model test. No claim of new literature-level novelty, causal model uplift or real measurement performance.
