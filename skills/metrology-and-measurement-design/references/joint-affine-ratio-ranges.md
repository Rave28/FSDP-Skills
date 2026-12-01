# Joint affine-ratio ranges (CAU16-JOINT-DENOMINATOR-001)

## Operation and boundary

When a target is a nonlinear function of coefficients derived from the same observations, optimize over their joint feasible image before marginalizing. Preserve genuinely shared primitive errors and calibrations. The following exact construction is useful for a squared root gap, a normalized quadratic discriminant or another target `y*y+alpha*x+beta*y+gamma`. It extends rather than replaces [exact uncertainty operators](exact-operators.md) and [block-normalized loading contrasts](block-normalized-contrasts.md). Prefer those existing operators for ordinary single ratios, common curved drift or a direct sufficient contrast. This is an optional operation, not a new workflow gate.

## Mathematical contract and proof

Admit a nonempty compact convex polytope in coefficient space, represented as the convex hull of a finite list of triples `(A_i,B_i,C_i)`. These may be images of vertices of a bounded observation polytope under an affine map. The list must generate the declared set; samples of an unknown set do not suffice. Require `C` to have the same strict sign everywhere, verifiable at all vertices. Map the triples to `p_i=(A_i/C_i,B_i/C_i)`.

For a convex combination with weights `w_i`, the ratio image equals the combination of `p_i` with weights `w_i*C_i/C`, where `C=sum(w_i*C_i)`. These are nonnegative and sum to one. Conversely any image weights `a_i` arise from the original weights proportional to `a_i/C_i` (normalized by their sum). This proves equality with the convex hull of `p_i`, including lower-dimensional degeneracies and either common sign of `C`.

For `f(x,y)=y^2+alpha*x+beta*y+gamma`, convexity gives a maximum at a vertex. A minimum can be chosen on the boundary: for each fixed y, minimize the linear x term over the horizontal slice; if alpha=0 either endpoint works. For a line or point use its relative boundary or whole line segment. Along the segment `(x,y)+t*(dx,dy)`, `0<=t<=1`, the only possible interior stationary point when `dy != 0` is

    t = -(2*y*dy + alpha*dx + beta*dy)/(2*dy*dy).

When dy=0 the objective is affine along the segment. Scan vertices and all vertex pairs, including valid stationary points. All actual hull edges are included, and additional chords lie within the joint set. The minimum and maximum are attained, and continuity on the connected set gives the entire interval. Recover extremizing original coefficient triples via the inverse weights above. This avoids assuming that an image-space interpolant is the same convex combination in the source space. The separate-axis comparator is exact only over the Cartesian product of the two marginal ranges; it is a conservative outer interval for the joint set.

The proof does not apply to arbitrary nonconvex sets, unknown vertex coverage, sign-crossing denominators, arbitrary higher-dimensional nonlinear functions, probabilistic coverage, or unqualified physical measurements. A convex relaxation may introduce physically impossible records; exact extrema over it need not be sharp for the actual system. An empty intersection with a separately required physical range is inconsistency, not proof by vacuity. For a union of polytopes, use separate admitted components and preserve union gaps unless an interval enclosure is the actual requested output.

## Executable interface

Python 3.10+ standard library. From the Skill root:

    python -B scripts/shared_quadratic.py examples/shared-quadratic-vertices.json
    python -B scripts/shared_quadratic.py examples/shared-quadratic-balanced.json
    python -B -m unittest discover -s scripts -p test_shared_quadratic.py -v

`joint_vertices`: JSON object with `mode`, `vertices` (1 to 128 rows [A,B,C]), and optional `alpha`, `beta`, `gamma` (defaults -4,0,0). Use JSON integers or exact integer/fraction strings, not floats or booleans. Fraction strings are limited to 512 characters; input file to 256 KiB. All dimensions and units must be made consistent in the source model. The Python API also accepts Fraction values. No network or writes to user files. Duplicate JSON keys and unexpected fields are rejected. The pair scan is quadratic in the supplied vertex count; do not silently truncate or generate enormous vertex lists. For larger problems use another justified optimizer or exact mathematical argument.

Returns `EXACT_DECLARED_RANGE`, `range`, `separate_axis_range`, `denominator_range`, `vertex_count`, and minimum/maximum witnesses (zero-based input vertex indices, rational convex weights, original triple). Fractions serialize as strings. `physical_compatibility_checked` is always false. `UNRESOLVED_DENOMINATOR` returns no objective range. No assertion that a denominator zero implies an infinite objective or physical impossibility; special canceling cases need a different argument. CLI exits 0 for a computed conditional range, 3 for a scoped unresolved/incompatible case, 2 for invalid input.

## Representative new use: robust root separation

For a dimensionless measured quadratic `C*z^2+B*z+A`, suppose independently justified joint coefficient uncertainty is the convex hull of

    (1/2,-3,1), (5,-10,2), (9/2,-27/2,3).

C is in [1,3]; the normalized discriminant `(B/C)^2-4*A/C` equals the squared separation of the two roots whenever real. Separate ratio axes yield [-1,23] and cannot certify strict separation. Exact joint optimization yields [7,15]. Thus every coefficient triple in this declared model has two distinct real roots separated by at least sqrt(7). A,C are positive and B negative, so both roots are positive. This is a fresh synthetic worked application to joint coefficient uncertainty, not a physical calibration or experimental record. The helper supplies exact endpoint witnesses at the first and second vertices. Neither root need be individually identifiable.

## Balanced-reference measurement adapter

Only when the physical bridge is admitted: fixed effective stiffness K in common work-conjugate coordinates, positive diagonal, three full invertible response matrices at reference levels t=0,1,2. Within each acquisition, unknown positive diagonal sensor and actuator factors are constant; they may differ across acquisitions. Offsets and crosstalk must be removed or bounded in a justified model. Use known reference springs k>0 and compensating ground shunts that preserve loaded diagonal entries while shifting both target offdiagonal entries by -t*k. Require simultaneous realizability, unchanged underlying system, sufficient pair coverage and valid inverse-response bounds. Do not assume a bound on raw response H is also a bound on its inverse X.

For r_t=X_ij*X_ji/(X_ii*X_jj), the gain factors cancel and the ideal model gives r_t=(b-t*k)*(c-t*k)/Q, Q>0 fixed across levels. Set A=r0, C=(r2-2*r1+r0)/2, B=r1-r0-C; C=k^2/Q>0. Then (b-c)^2=k^2*((B/C)^2-4*A/C). Derive admitted nominal ratio intervals from actual reference/error bounds; independent marginal boxes may be outer enclosures, not exact physical sets. No presumed reference realization or numerical error magnitude. This design is an alternative to earlier fixed-gain or four-setting designs, not a universal three-setting optimum.

`balanced_reference`: exactly `mode`, `ratios` (three ordered closed [lo,hi] intervals), `k` (positive known reference coefficient). Map the eight box corners to triples. If C_upper<=0 return `INCOMPATIBLE_POSITIVE_CURVATURE`; if C touches or crosses zero with positive upper bound return `UNRESOLVED_DENOMINATOR`. Otherwise return the scaled signed `range` and `separate_axis_range`; the `scale` field is k^2. If maximum<0 return `INCONSISTENT_NONNEGATIVE_TARGET`; otherwise return `CONDITIONAL_NONNEGATIVE_RANGE` and `nonnegative_range` (intersection with [0,infinity)). Witnesses are original coefficient triples for the SIGNED endpoints, not an assertion that clipped endpoints or those triples are compatible with a complete physical model. The signed interval can legitimately have a negative lower endpoint. With separately established nonempty physical compatibility, a lower bound greater than a squared tolerance certifies a violation, an upper bound at most the squared tolerance certifies within-tolerance behavior; otherwise unresolved. No claim of actual reciprocity by vacuous consistency. Full-network compatibility, physical reference construction, noise admission and other metrology procedures remain external obligations.

Source witness with k=1 and ratios [31/250,63/500], [187/500,47/125], [749/1000,751/1000]: the earlier coefficient-independent enclosure [0,4399009/1888689] was sharpened to [4657/16641,26657/14641]. The exact range excludes zero. The separate-axis range returned by the new helper is a different, already dependence-aware intermediate comparator; do not report it as the original algorithm's bound.

Adverse case: r0=1,r2=9,r1 in [0,9/2]. Corner-only evaluation would miss an interior record with zero gap. The exact signed relaxed range is [-9/4,28]; after the required nonnegative restriction it is [0,28]. Do not confuse those two contracts or infer a physical negative squared gap.

## Source and evidence

FSDP_BALANCED_REFERENCE_JOINT_BOUNDS_20261129.zip, SHA-256 f07677517565ab96bd0336f25da94764626f3b96c13dc070cef2e94c34c402d0, `research/JOINT_GAP_RESULT_EN.md`, `research/joint_gap.py`, `joint_results.json`; parent `research/RESEARCH_RESULT_EN.md`. The originating mathematical proof and code were inspected, and the supplied receiving state note reports byte-identical replay. Historical paired synthetic comparison: 734 to 790 resolved of 1420, no lost prior verdicts; 1267 tighter intervals. These are source results, not a new 1420-case run in this adoption task. New helper extends the same convex-image proof to an arbitrary admitted vertex hull and the declared quadratic family, adds explicit source witnesses and the distinct signed/clipped contracts. Local tests compare to a separate hull-boundary calculation, preserve earlier examples, and execute the fresh root-separation application. They do not establish global novelty, field validity, statistical coverage or causal model uplift. No original project, frozen experiment or native setting is changed by this reference.
