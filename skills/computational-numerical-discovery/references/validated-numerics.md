# Validated numerical certificates (rational polynomial scope)

Use exact interval arithmetic when an approximate root or extremum must become a rigorous claim. Natural interval evaluation is sound under the input box but can overestimate because repeated variables are dependent. Do not replace an enclosure by point samples. Floating-point implementations require directed rounding or a separately justified error bound; this helper instead uses exact fractions.

## Root certificate
Supply `mode: root`, `box` (1..4 closed rational intervals), and `polynomials` (one list of terms per equation; term {"c":"rational","powers":[nonnegative integer exponents]}). Optional invertible `preconditioner` C (otherwise inverse exact midpoint Jacobian) and `refinements` 0..4. Total degree <=8, at most 128 terms per polynomial. Do not submit arbitrary symbolic expressions.

Define T(x)=x-C f(x), so fixed points equal roots. At box center c, enclose the Jacobian interval H=I-C Df(B). By the mean-value integral, T(B) is contained in Y=T(c)+H(B-c). The infinity-norm bound q=max_i sum_j max(abs(Hij endpoints)) is a Lipschitz bound on the convex box. If Y subset B and q<1, Banach's fixed-point theorem gives existence and uniqueness in B. Intersect B with Y, repeat sound image enclosures to narrow the root. A component interval excluding 0 or disjoint B and Y excludes roots; otherwise report INCONCLUSIVE, not nonexistence. A singular midpoint Jacobian is only a failed preconditioner construction. A root on a boundary or with multiple roots may require splitting, a different formulation or a different theorem. These are exact rational calculations, not general interval Newton/Krawczyk libraries.

## Range certificate
Supply `mode: range`, `box`, `polynomial`, and `max_boxes` (1..256). Split a leaf box while preserving the union; enclose each polynomial range using interval arithmetic. The min/max over all leaf enclosures bounds the global extrema. Feasible point evaluations give an inner extrema pair and witnesses. If outer and inner match, the extrema are exact. Otherwise retain the gap. On a connected box the continuous scalar image is an interval. No statement about an unattained outer endpoint is allowed. Verify all boxes actually cover the original domain before accepting a partition certificate; this implementation uses explicit bisection only.

## Reuse
For a general numerical system, first establish the exact function and the input domain, then build a sound interval extension, derive a self-map or exclusion, and handle singularity, multiple roots, boundary and arithmetic errors separately. Use interval Newton or Krawczyk methods only under their exact inclusion and nonsingularity hypotheses. A certified model root is not experimental evidence or a proof that the model is physically correct. Use Constraint-Guided Constructive Synthesis for expression identities that tighten an enclosure and Dynamical Stability & Reachability for the dynamic claim, when these are distinct needs.

## Model-field boundary

Root mode admits only mode, box, polynomials, optional preconditioner and refinements. Range mode admits only mode, box, polynomial and optional max_boxes. Other top-level fields are invalid input, including additional domain constraints and fields belonging to the other mode. Explicitly bind any reduction or relaxation to the original domain before using a box certificate. Exact interval calculations are unchanged.
