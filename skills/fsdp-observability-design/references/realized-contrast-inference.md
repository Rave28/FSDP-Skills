# Realized-contrast inference: coefficient, remainder and observation margin

## Infer the target under the delivered intervention

Use when the original observations fail to distinguish a target, but controlled parameter variation is proposed to create a new contrast. Identify the admissible shared-world joint observation map F(w)=(F_0(w),F_1(w)), including how the actual intervention changes state, parameters, sensor and actuator. Require nonempty compatibility and target agreement on the relevant fibers. A relation derived for an ideal intervention cannot be applied to a different realization by renaming its parameter. If a new auxiliary parameter or dynamical state enters, recompute the observation map and the inferable target. For inventing and delivering the intervention, route only that subproblem to Scientific Experiment Architect.

For linear rational transfer functions with the same nonzero leading coefficient, let H_l(s)=m0/s^q [1+c_l1/s+c_l2/s^2+...]. If the first different normalized coefficient is at p, then R(s)=H_1(s)/H_0(s)=1+(c_1p-c_0p)/s^p+O(s^(-p-1)). This follows by dividing the series; identical lower coefficients cancel. Verify leading order, shared coefficients and target dependence in the actual model. A common multiplicative observation transfer cancels wherever the denominator is nonzero; unequal transfers or independent actuator-channel changes need their own model. If the contrast identifies only a product of target and nuisance, do not promote that to identification of either factor. Absence of an effect is evidence only under a model and sensitivity/coverage that would have exposed it.

Example: in the balanced-input finite thermal model with diagonal capacities, fixed conductance/loss matrix, zero initial deviations and a single sensor at j, an ideal change of C_i to C_i' produces R=1+g_ij (1/C_i-1/C_i')/s+O(s^-2). Attaching a mass through finite positive conductance kappa with no independent heat loss or excitation produces instead R=1+g_ij kappa/(C_i^2 s^2)+O(s^-3). The lower-order extractor can tend to zero despite g_ij>0. The next-order coefficient is informative if its calibration parameters are known. These are conditional leading coefficients, not uniform finite-band guarantees. If only the product is available and kappa can approach zero, a robust lower sensitivity bound for presence requires additional constraints or observations. The direct edge is defined within the admitted lumped model.

## Quantify a finite scalar contrast

If an admitted estimator statistic d_hat has |d_hat-Dg|<=E (including actual intervention discrepancy, measurement and calibration error in statistic units) for known nonzero D, then |d_hat/D-g|<=E/|D|. For g>=0, intersect this interval with the admissible range. A strictly positive lower endpoint excludes g=0 conditionally. For hypotheses g=0 versus g>=g_min>0, the corresponding full scalar error intervals are disjoint for all such values if |D|g_min>2E. If the inequality fails, overlapping outer intervals do not alone prove real-world ambiguity; construct compatible rivals to establish it. With uncertain D, optimize jointly over (D,g,nuisance) or use a sound outer bound; do not divide by a range including zero or use unrelated nuisance extrema to claim a sharp result. No uniform discrimination of arbitrarily small positive g follows from nonzero bounded error alone without further structure.

## Bound frequency-ratio error rather than take an inaccessible limit

At one admitted frequency, let Y_l=S_l H_l be the noiseless complex observations (including the common known input amplitude if applicable). Let measured z_l=Y_l+e_l with |e_l|<=eps_l; assume H_0,Y_0,z_0 nonzero. Let R=H_1/H_0, Q=Y_1/Y_0, Q_hat=z_1/z_0. Assume independently justified bounds |R|<=M and |S_1/S_0-1|<=eta, with S_0 nonzero. Then:

- |Q-R|<=eta M and |Q|<=(1+eta)M;
- Q_hat-Q=(e_1-Q e_0)/z_0;
- |Q_hat-R|<=eta M + (eps_1+(1+eta)M eps_0)/|z_0|.

This is a deterministic bound for complex phasor error, not a statistical confidence interval. The observed nonzero denominator can be used in the bound, but if it is tiny the bound will be large. To guarantee feasibility before acquisition, require a justified positive lower bound on it over the intended worlds/errors. Do not derive M or eta from the same disputed ratio unless a sound joint argument supports that inference. Separate multi-channel mismatch from a common multiplicative factor; the former may alter H itself.

Suppose the model gives an independently supported finite-frequency remainder |L_w(R-1)-g|<=B_w, with L_w a real linear functional on the complex contrast and operator norm ell_w. Then the estimator g_hat=L_w(Q_hat-1) satisfies

|g_hat-g| <= B_w + ell_w [eta M + (eps_1+(1+eta)M eps_0)/|z_0|].

For the ideal thermal contrast L_w(z)=-w Im(z)/D and ell_w=w/|D|. For the calibrated finite-contact contrast L_w(z)=-w^2 C_i^2 Re(z)/kappa and ell_w=w^2 C_i^2/kappa. The derivative order or large-frequency limit alone does not supply B_w. Additional uncertain calibration scales must be included in the model/bound. Joint controls and known dependence can tighten the triangle-inequality bound. If only a pointwise asymptotic remainder is known, do not assert a uniform certificate over a family of hidden systems. A positive response at one finite frequency also need not establish a direct edge: an indirect path can contribute the finite-frequency remainder.

## Worked scalar decision and failure cases

For D=0.05, eps+remainder bound E=0.01 in contrast units, and d_hat=0.04, g_hat=0.8 and the admitted interval is [0.6,1.0]. This excludes zero within the declared model. For g_min=0.3, |D|g_min=0.015 does not exceed 2E=0.02; for a complete additive-error interval model the two hypothesis observation sets actually overlap. For g_min=0.5 the margin is positive (0.025>0.02). These are synthetic numbers, not measured thermal performance.

If two worlds have the same product g*kappa (e.g. g=1,kappa=2 versus g=2,kappa=1), they agree on the second-order normalized coefficient when C_i is fixed. That coefficient alone does not distinguish their conductances; the full transfer or an independent contact calibration might. If kappa=0 is admitted, zero product is consistent with both absence and positive g. If all new modes are inaccessible, retain the original nonidentifiability or useful partial target. If known exact independent excitation already suffices, answer directly.

The formulas and examples adapt the FSDP capacity-contrast investigation (2026-11-27) and elementary ratio-error algebra. They do not certify real instruments, physical parameter invariance, model completeness or improved model behavior. The existing finite, linear and adaptive helpers retain their original contracts; no new numerical extractor is implemented by this reference.
