# When do calibration controls support the scientific claim?

## The capability

Use a passing control as a constraint on a nuisance mechanism, then ask whether it constrains the nuisance contribution in the science condition. A control's success can be real while its extrapolation is invalid. This operation both generates a rival mechanism and identifies what an additional control must measure. It is optional: no need to invent nuisance variables for a purely deductive problem or repeat it when the relevant relationship is already proved.

The gap addressed is specific: target-first inference alone does not say how to turn calibration observations into a claim about a different condition. The existing linear helper can perform that exact test after the nuisance mechanism is represented explicitly. The mathematical move is classical linear algebra, not a claimed new theorem or measured prompting advantage.

## Exact control-to-claim theorem

Let a common nuisance vector b∈R^n produce calibration observations c=Cb and science bias qᵀb. Assume at least one b is compatible with c. Over the unrestricted linear domain, the science bias is identified by these calibrations exactly when q lies in the row span of C.

If q=Cᵀw, then qᵀb=wᵀc. Otherwise a vector v exists with Cv=0 and qᵀv≠0; b and b+λv have the same controls and different science bias. This proves the obstruction and gives a constructive rival. Side constraints, bounded amplitudes or nonlinear nuisance laws can restrict that rival; check admissibility instead of transporting the unrestricted conclusion blindly.

Reuse `scripts/rowspace_target.py` with `matrix=C`, `target=q`, and `observations=c`. Its recovery weights are a transport certificate; its nullspace vector is a control-invisible nuisance direction. The helper does not itself construct C or q, validate their physical meaning, or solve the bounded-error problem below.

## A useful bound when exact identification fails

Suppose |Cb−c|≤δ componentwise and |b_i|≤B_i, with these bounds independently justified. For any chosen weight vector w, put r=q−Cᵀw. Then

|qᵀb−wᵀc| ≤ Σ_j |w_j|δ_j + Σ_i |r_i|B_i = E(w).

Proof: qᵀb−wᵀc=wᵀ(Cb−c)+rᵀb, followed by the triangle inequality and the declared bounds. Thus a science contrast D=θ+qᵀb yields

θ∈[D−wᵀc−E(w), D−wᵀc+E(w)].

If D itself has error at most η, add η to E(w). An unbounded component with nonzero residual makes this certificate unbounded. A sign conclusion requires the interval to exclude zero. A feasible nuisance witness is needed before interpreting any interval as a compatible physical range; inconsistent assumptions can make all inequalities vacuous.

Different weights can give different valid widths. Do not assume least-squares/pseudoinverse weights minimize this weighted absolute-error expression. This is a valid outer bound for any weights; do not claim it is sharp without an attaining construction or further optimization argument. Nonzero residual does not automatically make a useful decision impossible.

## Worked construction and sharpness

Take calibration rows C1=(1/2,1/2,0,0), C2=(0,0,1/2,1/2), science weights q=(1/4,0,1/4,1/2), c=(0,0) and |b_i|≤1/5. Exact controls imply b2=−b1 and b4=−b3, hence qᵀb=(b1−b3)/4∈[−1/10,1/10]. Both endpoints are attained: b=(1/5,−1/5,−1/5,1/5) and its negative. All intermediate values are attained by scaling. At D=3/100, the exact target interval is [−7/100,13/100]; even the sign is unresolved.

With calibration tolerances δ1=δ2=1/100, choose w=(0,1/2). The residual is r=(1/4,0,0,1/4), so E=1/200+1/10=21/200. This bound is sharp: b=(1/5,−1/5,−9/50,1/5) attains +21/200, and its negative attains the lower end. At another observed D=11/100, the target lower bound is 1/200>0: useful sign certification is possible despite lack of exact identification. This changed observation is a separate illustration, not a revision of the original result.

An added feasible control with weighting q and known nuisance observation directly identifies the bias. It is only a mathematical design candidate until that control is physically implementable without changing the target process.

## Prevent a simulator from answering its own assumption

A generator that sets b=0 cannot test whether real science-condition bias is zero. Repeating it or using a separately written estimator tests conditional computation, not the missing nuisance hypothesis. Construct a challenger within the declared scientific possibility set that agrees with the controls and changes the target. If no challenger survives an actual proof, retain that positive result; do not manufacture skepticism.

A useful simulation varies a scientifically relevant premise or mechanism and obtains a discriminating consequence. Synthetic data remain useful for implementation, sensitivity, counterexamples and conditional theory. The problem is the inference made from them, not their synthetic origin.

The common-b assumption matters: if the controls use b and science uses b+d, add qᵀd to the bias analysis. If the intervention also changes the physical target process, a valid electronic cancellation formula does not establish a common physical signal across modes. Establish the shared mechanism or state the conditional scope.

## Provenance and validation limits

REPORT_012.md, read in full on 16 November 2026, reports a source-tagged readout construction, an overlap bound and a counterexample where mode-dependent physical dynamics defeat the intended cancellation despite exact electronic gating. It parks sensor iterations 002–012 pending a physical sensor specification. Source: library_file_id libfile_a1fd16732bf08191b654796253da9cf9. These are source-reported outcomes here; its hardware feasibility and full simulations were not reproduced in this revision.

The control-to-claim result above was derived in this revision. Local exact-rational checks exercised the existing rowspace helper, endpoint witnesses, 361 feasible grid cases under the noisy controls, a control that restores identification and the positive-sign example. The universal inequality follows from the displayed derivation; the grid is not a universal proof. No new helper was necessary. A fresh-context model check was attempted but returned a workspace-credit error before any response; it supplies no behavioral or comparative evidence. No general creativity gain or global novelty is established.
