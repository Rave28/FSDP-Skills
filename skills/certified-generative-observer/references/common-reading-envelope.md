# Target switching through a common-reading envelope

## General operation: retarget a result without erasing its obstruction

When an established result gives a compatible family instead of identifying a unique mechanism, retain the family and change only the question deliberately: pointwise bounds, a certified common action, or an optimal robust design. Do not label these answers as identification. A reusable intermediate representation must be sufficient for each offspring and lift back to the original admissible worlds. Check a direct robust optimization route first if it already suffices.

For loss L(a,w), nonempty W and a common admissible action set A, an exact single-world saddle certificate is: choose w0 in W and a* in A such that a* minimizes L(a,w0) over A and w0 maximizes L(a*,w) over W. Then for all a, max_w L(a,w) >= L(a,w0) >= L(a*,w0) = max_w L(a*,w). This proves robust optimality without identifying the world. The certificate is sufficient, not necessary: with two actions and two worlds, losses (0,2) and (2,0), the deterministic worst-case optimum is 2 but no single world certifies it by this route. Do not substitute common individual optimum, randomization, posterior average, or worst-case parameter identification for the declared robust objective. Other domain-specific certificates may be needed.

## Exact reusable algebraic generator

Let d>=1, h in a declared nonempty compact interval I contained in [0,infinity), x>=0, and

    R_h(x) = P_h(x)/(1+h*x)^d,  degree_x P_h <= d.

Suppose d+1 distinct positive settings x_i have exact common readings r_i, i=1,...,d+1, for every h in the family. Let A(h)=P_h(0). For an arbitrary h, polynomial interpolation fixes

    P_h(x) = sum_i r_i (1+h*x_i)^d product_{j != i} (x-x_j)/(x_i-x_j).

Thus its coefficients are polynomial in h of degree at most d. Define K(x)=product_i (x-x_i)/product_i(-x_i). Then the exact identity is

    partial_h R_h(x) = A'(h) K(x)/(1+h*x)^(d+1).

Proof: the derivative numerator (1+h*x) partial_h P_h(x) - d*x*P_h(x) has degree at most d+1 in x. It vanishes at all d+1 settings by the fixed readings. Its value at x=0 is A'(h). These facts determine it as A'(h)K(x), including the identically zero case. The denominator has no zeros on the admitted domain.

### Offspring 1: uniform finite envelope

For any fixed x>=0, extrema over I occur at endpoints or at roots of A'(h) in I; when A' is identically zero, all R_h are identical. The same candidate parameter set works for every x. Since degree_h A' <= d-1, at most d+1 distinct candidates are needed for a single nondegenerate interval when A' is not identically zero. A finite union of closed intervals is handled by their actual endpoints and the included roots (at most 2k+d-1 for k intervals); never fill gaps between components. This is exact only when the full admitted parameter set is supplied or when explicitly taking an outer bound. An outer interval can overestimate risk and change the chosen optimum. No physical feasibility is inferred from interpolation.

### Offspring 2: finite exact robust design on a compact setting interval

For the exact finite parameter set from offspring 1, minimize max_i R_{h_i}(x) on a closed bounded setting interval contained in [0,infinity). Include its endpoints. Between intersections of distinct candidate functions, the active ordering cannot change. The derivative numerator in x for each candidate, (1+h_i*x)P'_i(x) - d*h_i*P_i(x), has degree at most d-1 (the degree-d terms cancel). Include all admissible roots of each nonzero derivative and all admissible intersections of nonidentical candidate functions. Identical functions can be merged; a constant active function has a minimum at a boundary of its active interval. Continuity on the compact domain proves the resulting finite candidate set contains a minimizer. Pairwise intersections are roots of P_i(x)(1+h_j*x)^d - P_j(x)(1+h_i*x)^d, a polynomial of degree at most 2d. Common readings supply d+1 roots, so after division by their product a nonzero residual has degree <= d-1. Include its additional roots; do not assume the original reading intervals are sufficient. A single-world saddle can be simpler if verified. For unbounded x, analyze the limit at infinity and attainment separately; the finite compact result does not prove attainment there.

### Offspring 3: distinguish sensing from action

Settings where compatible functions disagree are candidates for new observations; settings with small worst-case loss are candidates for operation. The two objectives need not coincide. Preserve the original sensing target if the user needs identification; robust operation does not discharge it.

## Fresh checks and failure boundaries

- With d=2, readings (1,1),(2,2),(3,5/2), h in [0,2], A'(h)=3h-3. At x=4, candidate h=0,1,2 give 5/2,14/5,151/54. The exact upper value is attained at the interior h=1, not an interval endpoint. Endpoint-only evaluation is unsafe.
- With d=2, readings (1,1),(2,2),(3,14/5), two compatible parameter values h=0,1 give a difference whose numerator is a nonzero constant times (x-1)(x-2)(x-3)(x-5). Thus another crossing at x=5 is possible in the general rational class. This is not a counterexample to a narrower physical model with additional restrictions.
- If degree_x P exceeds d, fixed d+1 observations no longer determine the numerator or derivative factor. For d=1 and P_h(x)=h^2(x-1)(x-2), both readings are zero but the claimed identity fails, e.g. h=1,x=3. If readings are noisy or poles are permitted, derive new compatible families; the exact fixed-root proof is not a noise-robust certificate.
- No claim of global originality follows from this derivation. It gives target-specific mathematical consequences under explicitly stated assumptions; any measurement or material interpretation requires independent admission.

## Optional local calculator

With Python and SymPy available, run `python -B scripts/common_reading_envelope.py examples/common-reading-envelope.json` or a declared fixture with `readings`, `h_interval`, `query`. Exact JSON integers or rational strings only; nodes must be distinct positive rationals, and the interval/query nonnegative. The helper interpolates, checks the factor identity and returns exact candidate parameters (including real algebraic roots), their values, and symbolic Min/Max. The original `analyze(readings, h_interval, query)` and `h_interval` fixture retain the single rational-bounded closed-interval contract and CLI output. The optional `analyze_union(readings, h_intervals, query)` / `h_intervals` fixture accepts a nonempty finite union of closed intervals, including point components, at a fixed rational query. Supply exactly one interval field. An endpoint is a rational integer/string or an object `{"polynomial":[420327,1038,-1177],"isolation":["51/1000","52/1000"]}`: descending rational coefficients of degree 1..16 with nonzero leading coefficient, and strictly ordered rational bounds containing exactly one distinct real root in their open interval. Repeated roots count once. No arbitrary symbolic input or floating endpoint approximation. SymPy performs real-algebraic comparisons; an unresolved ordering stops the helper rather than guessing. Overlapping or touching parameter intervals are merged, not separated by fictitious gaps. Excluded stationary parameters are not included. The global `lower`/`upper` enclose the full image; each `components` row gives exact extrema and their parameter witnesses for that connected parameter component. By continuity its image is the whole closed interval between its extrema; the exact attainable value set is the union of these images, which can be disconnected. Do not report the hull as a filled attainable interval. For the LDR example, the supplied lower endpoint solves 420327*h^2+1038*h-1177=0 and is isolated between 51/1000 and 52/1000; the upper endpoint is 5/3. The historical physical-model compatibility proof remains a separate premise. For a simpler disconnected example with readings (1,1),(2,2),(3,5/2), query 4 and parameter set {0,2}, the attainable values are {5/2,151/54}, not the full interval between them. Neither contains the excluded h=1 maximum 14/5 of the filled parameter hull. It does not validate physical membership, derive the feasible set, solve continuous robust design, infer parameters, or establish empirical performance. For larger degrees algebraic root work can be expensive; use direct derivation or an appropriate verified solver rather than forcing this helper. If dependencies or exact comparisons are unavailable, keep the analytic construction and do not substitute unreported approximations. Tests are exposed development checks, not independent agent evaluations.
