# Positive moment envelopes and simultaneous future targets

Use only when a finite positive measure on a declared bounded scalar support and its first three exact moments are established, and more than one related downstream moment or prediction matters. This is a classical principal-representation construction (Markov moment theory), not a novelty claim. A single direct Cauchy-Schwarz bound may be enough for one target. Do not substitute moment bounds for mechanism identification.

## Exact construction

Let D_k = integral q^k dM(q), M nonnegative, D_0>0, q in [l,u] subset [0,1], l<u. Define mu=D_1/D_0, v=D_2/D_0-mu^2. Feasibility on the closed support is exactly l<=mu<=u and 0<=v<=(mu-l)(u-mu). Necessity follows by integrating (q-mu)^2 and (q-l)(u-q). If v=0 the Dirac measure of mass D_0 at mu is the unique measure. Otherwise mu is interior. Put t=mu+v/(mu-l), r=mu-v/(u-mu). The two profiles are:

- L: nodes l,t with masses D_0*(t-mu)/(t-l), D_0*(mu-l)/(t-l).
- U: nodes r,u with masses D_0*(u-mu)/(u-r), D_0*(mu-r)/(u-r).

They are nonnegative and have the prescribed mass, mean and variance. At the maximal variance both reduce to the same endpoint-supported measure. This proves sufficiency, not uniqueness in the interior.

For every real C^3 function f on [l,u] with f''' >= 0, L minimizes and U maximizes its integral among all compatible measures. Construct the quadratic Hermite interpolant p_L matching f(l), f(t), f'(t). The remainder equals f'''(xi)*(q-l)*(q-t)^2/6 by the repeated-node interpolation remainder theorem (at nodes use equality), hence p_L<=f. Similarly p_U matches f(r),f'(r),f(u), with remainder f'''(xi)*(q-r)^2*(q-u)/6<=0, hence f<=p_U. The integral of any quadratic depends only on the three moments, and the interpolant equals f on the relevant profile support. This proves sharpness with both attaining witnesses. For f'''<=0 reverse the roles. In particular all powers q^k, integer k>=3, share these same extremizers simultaneously, as do nonnegative sums of those powers. No independent choice of a different hidden measure per target is needed. For one arbitrary signed combination check the actual sign condition or solve the actual moment problem; the two profiles need not be extremal. For instance a product of squared differences from all four profile nodes vanishes at both profiles but is strictly positive at other compatible interior supports. Do not infer the full joint feasible set from coordinate bounds.

## Open support and original semantics

If support is (l,u), feasibility requires l<mu<u and 0<=v<(mu-l)(u-mu). For v=0 the interior point is admissible and extrema are attained. For positive interior variance the two closed principal profiles are generally limiting, not admissible. For powers k>=3 the interpolation inequalities are strict off the contact sets in the interior (equivalently use positive divided differences), so neither extremum is attained. Shrinking both endpoints inward by a positive delta sufficiently small preserves feasibility and gives genuine two-node approximants; send delta to zero. Convex mixtures preserve the moments and fill every value strictly between the bounds. Do not describe the entire closed interval as realizable on an open support.

One application is Y_i=P(i)+sum_j B_j q_j^i, B_j>0, 0<q_j<1, degree(P)<m with common polynomial over the block. D_i=(I-E)^m Y_i=sum_j B_j(1-q_j)^m q_j^i. For a compatible finite interior measure, lift via B_j=c_j/(1-q_j)^m and determine P from the first m raw values; its residual differences vanish. With fixed first m values, discrete summation gives, for m>=1 and n>=m,

    Y_n = sum_{j=0}^{m-1} binom(n,j) Delta^j Y_0
          + (-1)^m sum_{i=0}^{n-m} binom(n-1-i,m-1) D_i.

The binomial weights are nonnegative. Therefore the same two profiles simultaneously give the raw future bounds (reverse lower/upper for odd m). For m=0 use Y=D. If q=1 is forbidden or makes B_j singular, an endpoint extremizer of the transformed moment problem is not a physical original-model witness; use admissible interior approximants and only finite-horizon limits. Do not claim a uniform infinite-horizon approximation or finite original amplitude bound. A positive measure is an admitted mathematical class, not evidence that the physical system is a positive mixture. Signed coefficients, different background per observation, unequal grid, noisy moments, unknown support, and independent calibration errors require a new derivation.

## Executable scope

`python -B scripts/positive_moment_envelope.py examples/positive-moment-open.json` accepts only exact positive-mass triples, a rational support in [0,1], open/closed boundary, and requested integer powers 3..1000. It returns rational profiles, sharp bounds, attainment flags, three exact interior approximants when needed, or a scoped inconsistent-input result. It does not fit noisy observations, optimize arbitrary functions, verify a physical model, or claim performance improvement. Run `python -B -m unittest discover -s tests` for the local suite. The exposed example is development material.

Classical background: NIST DLMF 18.40(ii), https://dlmf.nist.gov/18.40 ; Karlin and Studden, Tchebycheff Systems (1966), principal representations. This optional operation does not replace the common-reading rational-family generator: the underlying compatible set and proof are different. The exact two-point construction and original-semantics lift must be established for the receiving target before reuse.
