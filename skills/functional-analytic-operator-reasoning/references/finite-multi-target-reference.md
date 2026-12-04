# One freely selectable exact reference for finitely many unit targets

Local v1.4 candidate. Source: `FSDP_CUMULATIVE_SKILL_INTEGRATION_20261130.zip` (SHA-256 `623da840845c5ab38ede9e90c581986ce24d1474b6ab941a741ea7a503a91ffd`), member `project_sources/CUMULATIVE_DISCOVERY.md` (SHA-256 `2c7277f8d543506c007c4e4e8744fe97608068ed32da78459ebcc3a0941058a0`), first section. The source establishes the two-target case. The finite-family extension below is a new local derivation, not a priority/novelty claim or an empirical result. Retain the simpler two-target formula when applicable.

## Model and exact result

Use only an admitted real Hilbert residual ball `v in K, ||v|| <= r` after exact compatible observations, with closed residual subspace K and no unresolved unbounded target nuisance. Let `g_i in K`, `i=1,...,m`, be finitely many unit target representers, with known affine contributions separated. All unit reference directions `a in K` must be admissible in the mathematical model. One exact additional observation is `s=<a,v>`.

The source's orthogonal decomposition applies to every target: for a compatible `|s|<=r`, its sharp marginal radius is `sqrt((r^2-s^2)(1-<a,g_i>^2))`. Endpoints for different targets need not be simultaneously attained. Worst outcome `s=0` is feasible. Thus maximize `min_i |<a,g_i>|` over unit a. Put

`D = max_sigma dist(0, conv{sigma_i g_i : i=1,...,m})`,

where each sign is +/-1. It suffices to fix the first sign positive because global sign reversal preserves distance. The sharp optimum worst-case marginal radius is `r sqrt(1-D^2)`; at any compatible measured outcome of the chosen optimum direction, the worst marginal radius is `sqrt((r^2-s^2)(1-D^2))`.

## Proof and certificates

For a given sign pattern let `C` be the convex hull of its signed target vectors `p_i`. It is compact in its finite-dimensional span. Let c be its unique minimum-norm point. The projection characterization is `<c,p_i> >= ||c||^2` for every i; conversely these inequalities and `c in C` prove minimum norm, by expanding `||z||^2=||c||^2+2<c,z-c>+||z-c||^2` for every z in C. A certificate is a simplex weight vector `lambda` with `c=sum_i lambda_i p_i`, plus all inequalities.

For any unit a, choose signs to make `<a,p_i>=|<a,g_i>|`. Then `min_i |<a,g_i>| <= <a,c> <= ||c|| <= D`. Conversely a maximizing pattern with c nonzero has unit direction `a=c/||c||`, satisfying `<a,p_i> >= ||c||=D` for every i. The global maximum D is positive: a finite union of proper hyperplanes cannot cover the finite-dimensional span of the nonzero g_i, so some unit direction has every projection nonzero. This avoids normalizing a zero certificate in a losing sign sector. The upper and attaining lower witnesses prove the formula, not just a local optimum. When r=0 every marginal radius is zero. For two unit targets the two hull distances give `D^2=(1+|<g_1,g_2>|)/2`, precisely the retained bisector result. For m orthonormal targets, `D^2=1/m` and an equal-weight direction attains it.

For finite rational coordinates use the optional exact helper `python -B scripts/multi_target_reference.py examples/multi-target-reference.json`. Input regime is `exact_finite_unit_targets_residual_euclidean_ball`, `targets` is a list of 1..8 equal-dimensional rational unit vectors (dimension 1..16), `r_squared>=0`, optional `s_squared` in [0,r_squared]. Use integer or exact rational string values, not floats. The script enumerates sign patterns and supports for the convex projection. A minimal convex representation of c uses affinely independent support: if affinely dependent, a nonzero signed weight adjustment of zero sum preserving the point can remove one positive weight. On such support the equality-constrained Gram system with the weight-sum constraint is nonsingular (its homogeneous solution would be a zero-sum affine dependence). Solving it exactly and checking nonnegativity and all projection inequalities supplies a certificate for each sector. Returned `direction` is an unnormalized rational vector c; normalize with `direction_norm_squared`. Check all sectors, including zero-distance ones; do not use a positive feasible direction alone as proof of global optimality. Worst and conditional squared radii are separate. The method has exponential cost; use the analytic proof, known structure or a separately justified optimization method beyond the helper limits. It is not a general large-scale convex solver. Python API additionally accepts an outer tuple; JSON uses arrays.

## Source-bound normalized contrast example

Retain the historical residual r=4, `g1=(1,0)`, `g2=(3/5,4/5)`. Add the new declared target `g3=(g2-g1)/||g2-g1||=(-1,2)/sqrt(5)`. Put `t=1/sqrt(5)`. The signed Gram off-diagonal entries before sign changes are `3/5,-t,t`. With first sign + the four exact certificates are:

| Signs | Convex weights (in target order) | Distance squared |
| --- | --- | --- |
| +++ | (1/2,0,1/2) | (1-t)/2 |
| ++- | (0,1/2,1/2) | (1-t)/2 |
| +-+ | (1,1,2t)/(2+2t) | 0 |
| +-- | (1/2,1/2,0) | 1/5 |

For each row compute c from the weights. The active vertices give inner product `||c||^2`; the remaining vertex, when present, has nonnegative slack `t-1/5`. Hence `D^2=(1-t)/2`, achieved by normalizing `(g1+g3)/2` or `(g2-g3)/2`. The historical two-target optimum `(2,1)/sqrt(5)` is orthogonal to g3, leaving worst squared radius 16. The new optimum is `8(1+t)` (about 11.577709); the reduction in squared worst radius is about 27.6393%. Pairwise sharp bounds alone only force worst squared radius at least `8(1-t)`, about 4.422291, which is not attainable for the three-target family. This is a genuine joint obstruction. The added normalized target is algebraic, not rational, so use these symbolic certificates rather than pass rounded coordinates to the rational helper.

An independent exact two-dimensional route checks individual target directions and both signed bisectors of every nonparallel pair. Indeed a positive maximum of the minimum of squared projections is either in a smooth segment governed by one target (then parallel to it), or at equality of two distinct active squared projections (a signed bisector). Identical or antipodal pairs impose the same squared projection. This simpler route is preferable in an ordinary planar problem. The local rational regression tests compare 120 three-target multisets from eight directions against this separate planar oracle and verify every sign certificate; additional tests preserve two-target reduction, orthonormal geometry, invariance, degenerate targets and invalid-input refusal. The algebraic contrast was checked separately with exact symbolic expressions. These are development checks, not model-benefit experiments.

## Boundaries

Do not extend the formula silently to unequal target norms/weights, restricted realizable directions, non-Euclidean sets, noisy extra observations, unremoved affine nuisance, arbitrary simultaneous vector loss, or multiple new reference directions. With a finite offered menu evaluate each legal direction directly; the free-direction optimum is only a lower bound on the attainable worst radius for the menu. For more than one observation or different uncertainty sets, derive the actual conditional geometry. The owner of the physical measurement/admissible direction contract remains Metrology/Observability Design. This optional operation proves a mathematical design under the stated premises, not sensor realizability, safety, observed physical data, worldwide originality, or increased model creativity.
