# Revision-stable sign certificates for evolving measurement bounds (CAU-08)

Use when repeated revisions to a declared measurement model make a previously accepted sign certificate inactive or require new combinations of old certificates. A direct contrast, direct rederivation or already adequate metrological method is preferred for a one-pass result. This optional helper neither replaces the sharp bounded-curvature operators nor solves arbitrary nonlinear identification.

## Admit the physical bridge first

Let the target be a stable threshold-centered scalar x, readings y_i, known physically realized polarity p_i in {-1,0,1}, positive gains g_i, unrestricted additive nuisance B beta, shared bounded factors H eta (|eta_j|<=rho_j), and bounded independent-coordinate residual e_i. For `y_i=g_i*(p_i*x+delta_i)+(B beta)_i+(H eta)_i+e_i`, if an admitted `g_i<=U_i`, `|delta_i|<=D_i`, `|e_i|<=eps_i` are available, set `r_i=U_i*D_i+eps_i`. A genuinely zero input reference has p_i=0; a nominal averaging reference with unknown proportional leakage is not zero. To add its leakage to the residual envelope requires an admitted target magnitude, leakage and gain bound. An unbounded gain with a nonzero input-referred error does not supply a finite output-error bound. If input-referred error is zero, a direct output bound can be used without an upper gain bound. Preserve physical preparation, settling, common-mode and within-block pilot applicability; do not infer any bounds from the helper or data-sheet labels.

For each sign hypothesis, allow arbitrary nonnegative independent amplitudes z_i at active readings, and zero at reference readings. The closed relaxation for x<=0 is `y=B beta - diag(p) z + H eta + e'`, with `|e'_i|<=r_i`. For x>=0 use the opposite signal sign. These sets contain the corresponding actual records. The outer relaxation deliberately forgets coupled gain/target restrictions and zero-gain exclusions. An exclusion is sound; failure to exclude does not construct actual physical rival worlds. Exclusion of both sets means model/record inconsistency, not success by vacuity. If only one set is excluded, the strict sign follows conditional on actual physical consistency. If neither is excluded, abstain from a strict sign under this certificate. Do not infer zero or general impossibility. For correlated residuals, preserve their shared factors; do not multiply marginal ranges into a fictitious exact uncertainty class. Use this only with an admitted outer envelope. For general smooth drift, retain the existing exact curvature kernel; a single shared quadratic coefficient is a narrower physical hypothesis, not a bound for every smooth drift law.

## Compile once, revise against the current model

Eliminate each coordinate's box residual and one-sided amplitude. For x<=0 use `-p_i*(B_i beta+H_i eta)<=r_i-p_i*y_i` on active readings; for references use both signs, and impose `+/- eta_j<=rho_j`. For x>=0 reverse the active sign. Each gives a system `A v<=b`. With fixed polarity, row identities, B and H, only the right-hand side b changes with readings or admitted radii. By Farkas' alternative infeasibility is equivalent to `lambda^T b<0` for some `lambda>=0`, `A^T lambda=0`, `sum lambda=1`. The normalized multipliers form a compact polytope (possibly empty). Retain all its vertices; a linear objective obtains its maximum at a vertex. The helper enumerates independent supports of the augmented equalities exactly with rational arithmetic. Each vertex carries a strict affine guard `-lambda^T b>0`. A currently negative margin is not grounds for deleting a structural guard: it may become the only useful certificate after a revision. This is exact for the closed linear relaxation, over continuous RHS revisions, not a discretization or proof of worldwide novelty.

For a declared tightening direction `b(t)=b-t*d`, `d>=0`, a guard with margin m and positive rate `lambda^T d` becomes active iff `t> -m/(lambda^T d)`. If none is active, the minimum of those ratios is the infimum of a successful t; strict inequality matters. If no rate is positive, this direction cannot restore exclusion. Check the actual achievable range of t and physical constraints separately. A proposed gain or reference improvement is a requirement, not a measured improvement.

For an added **unrestricted** nuisance column E with the same constraint rows, intersect the old normalized multiplier polytope with `E^T lambda=0`. If old generators are columns of V, express `lambda=V alpha` with nonnegative alpha summing to 1; impose `(E^T V)alpha=0`, enumerate that simplex section and map its generators back. The image spans the new certificate polytope (possibly with nonvertices). Filtering old vertices alone is incomplete: old e1,e2 for an empty nuisance matrix acquire the valid mixture (1/2,1/2) after adding column (-1,1). Changes of observation identities, timing, polarity, coefficient meanings, new constraint rows, removal of unrestricted nuisance columns or novel physical coupling require rederivation or a separately proved bridge. Never modify the matrix silently to preserve a prior decision. No universal runtime advantage is claimed; use direct LP for larger problems.

## Optional standard-library helper

From the skill root, run the bundled 11 tests with `python -B -m unittest discover -s scripts -p test_measurement_revision.py -v`. For interactive reuse, import from `scripts`:

```python
import sys
sys.path.insert(0, 'scripts')
from fractions import Fraction as F
from measurement_revision import Measurement, envelope, GuardSystem
m=Measurement([1,-1,1], [(1,t) for t in (-1,0,1)])
y=[1,-1,1]
s=m.state(y,envelope([2]*3,[F(1,2)]*3,[F(1,4)]*3))
assert s.classification=='UNRESOLVED'
assert s.positive.tightening_threshold([F(1,2)]*3)==(F(1,2),True)
s.revise(y,envelope([F(5,4)]*3,[F(1,2)]*3,[F(1,4)]*3))
assert s.classification=='POSITIVE_CONDITIONAL'
```

The example requires a new admitted common upper gain strictly below 3/2 (not an assumed physical result). `Measurement(p,B,H=None)` accepts a nonempty polarity vector, rectangular row matrices (rows may be empty), and at least one active polarity. `state(y,r,rho=())` and `revise(y,r,rho=())` take exact integers, Fractions or rational strings, with nonnegative radii. `positive` tests exclusion of the nonpositive closed relaxation; `negative` tests exclusion of the nonnegative one. Classifications: POSITIVE_CONDITIONAL, NEGATIVE_CONDITIONAL, INCONSISTENT_RELAXATION, UNRESOLVED. `witnesses` returns actual multipliers in matrix row order; `margins` gives all strict guard scores. `last_touched` counts affected guard scores, not every operation or runtime. `GuardSystem(A)` is the generic fixed-row form; `extend_columns(extra)` returns a separate system with added unrestricted variables and no mutation of the old one. The helper rejects dimension errors and negative radii; `SearchLimit` is unresolved, not impossibility (default 200,000 candidate supports per compilation). No access or physical calibration is supplied by this library. It uses exact arithmetic, not statistical confidence or field evidence.

Source: CAU-08 cross-domain transfer of CAU-07 guarded revision and CAU-06/I03 threshold sign and realized reference proofs, 28 November 2026. Mathematical construction and local checks only. The preserved metrology tools remain owners of sharp drift support, ratios, dynamic mechanics and physical qualification.
