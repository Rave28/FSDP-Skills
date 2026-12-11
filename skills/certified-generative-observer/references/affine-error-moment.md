# Affine correction moment lifting: one scalar, next raw reading

## Exact contract

Use for a finite positive exponential mixture `Y_i=P(i)+sum B_j q_j^i`, degree P < m, positive finite B_j, q_j in a **closed** interval [l,u] with 0<l<u<1. The observed rational record z has exactly m+3 equally spaced indices 0,...,m+2. Correction is Y_i=z_i+p_i*h with rational p and one shared h in a closed rational interval. The model and hard error bounds are declared, not estimated or certified by the helper. Require positive transformed mass for every h in the offered interval; otherwise the helper rejects rather than silently changing the problem. Only the next reading Y_(m+3) is optimized.

## Derivation and certificate

Define s_i=(I-E)^m Y_i, i=0,1,2; the s_i are affine in h. With a=s0>0,b=s1,c=s2, exactly the following constraints describe existence of a positive measure on [l,u]: b-la>=0, ua-b>=0, ac-b^2>=0, (l+u)b-lu*a-c>=0. Necessity follows by integrating q-l,u-q,(q-b/a)^2 and (q-l)(u-q). Sufficiency follows from the two principal representations in positive-moment-envelope.md: variance zero gives a single atom; positive variance gives the two endpoint-contact profiles. They share the triple exactly. Their third moments are

    L3=l*c+(c-l*b)^2/(b-l*a),
    U3=u*c-(u*b-c)^2/(u*a-b).

These are the sharp bounds by the nonnegative polynomials (q-l)(q-t)^2 and (u-q)(q-r)^2, or the two 2x2 PSD Schur complements. If a denominator vanishes at an admitted point, the mass is at that endpoint, and s3=a*endpoint^3. Since s_i(h) are affine, feasibility boundaries are roots of degree <=2 polynomials. The admissible subset of the h interval is itself closed and convex (preimage of the closed moment cone with a>0), or empty. The next raw target is

    Y_(m+3)=(-1)^m*[s3-sum_(j=0)^(m-1) (-1)^j binom(m,j) Y_(3+j)].

For odd m exchange the moment lower/upper profiles. Each conditional target is quadratic-over-affine plus an affine term. All global extrema on the feasible interval occur at endpoints or derivative roots (degree <=2 after cancellation). Constant profiles and singleton feasible intervals are handled. Conditional envelope continuity at a zero denominator follows from bounded support and concentration at the endpoint (the moment triple forces the endpoint Dirac). At every candidate the script constructs exact profiles, checks all three moments, positive weights and support. At each selected extremum it reconstructs original amplitudes B=c_j/(1-q_j)^m and the Newton polynomial matching the first m corrected readings. The finite-difference recurrence then forces every remaining prefix reading and the extremal next reading. These are attaining models, not just dual bounds. Exact sign comparisons are required; any unresolved algebraic sign raises instead of returning an estimate.

This is a new scoped consumer of the existing generator, not a claim of global novelty. The classical moment-cone framework is not a new theorem. In CIE-03 the closed-support example has lower 633/4096 at h=1/64, upper 343/2048 at h=0; different horizons can optimize different h. The helper does not extrapolate a global pair of profiles to later horizons. Open support closure requires a separate valid interior witness and density argument, and nonconvex error sets may have inadmissible components. A polynomial correction canceled in moments can still change a raw target.

## Usage

JSON fields: order (integer 0..16); readings, correction_coefficients (m+3 exact rational/decimal strings or integers); support, h_interval (two rational values each). No extra fields. Use `python -B scripts/affine_error_moment.py examples/affine-error-moment.json` (SymPy). Output INCONSISTENT for empty feasible set, otherwise COMPATIBLE_CLOSED with exact algebraic expressions for feasible h, selected values, correction witnesses, original models and checked candidate values. INVALID/UNRESOLVED exits if input outside contract or exact comparison undecided. No network, external effects, native installation, or user data.

## Evidence limits

New development cases are not blind performance trials. The full original model is an equal mathematical comparator. Direct LP on a finite support grid is an inner approximation, not a continuum upper certificate. Use the proof and reconstructed original witnesses for sharpness. No measured sensor error, probability coverage, runtime advantage, or improved model cognition inferred. Retain prior exact and component-aware generators.
