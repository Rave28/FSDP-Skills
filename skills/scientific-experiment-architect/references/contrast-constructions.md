# Construct the experiment from a rival difference

## Eliminate nuisance, retain the scientific signal

For a candidate design u, suppose observations y=N(u)eta+f_h(u)+e, with nuisance eta in a declared class, mechanism h, and joint error e in E_h. A linear contrast w with w^T N=0 removes the shared linear nuisance. Compare the actual projected possible sets w^T(f_h+E_h), not only their centers. If disjoint, the contrast discriminates within that class. If they overlap, this particular contrast cannot guarantee discrimination; other observations may. For unrestricted linear nuisance, projection to the full quotient by its column space preserves exact compatibility. With bounds, nonlinearities, shared latent errors or nonidentical nuisance spaces, use joint feasible predictions. Derive how physical controls create a useful contrast; do not assume their effects independently adjustable.

For bounded independent component errors |e_i|<=eps_i (full box, not probabilistic independence), the exact worst-case contrast error is sum |w_i| eps_i. For known shared error directions Bz, add B to the nuisance matrix only if its parameters obey the declared relation; exact cancellation may improve the bound. For covariance Sigma under a justified stochastic model the variance is w^T Sigma w, not the box bound. Do not compare these as the same guarantee.

## Worked example: make hidden curvature detectable

Two rival laws at controllable u:

    H0: y(u)=b+a*u+e(u)
    H1: y(u)=b+a*u+k*u^2+e(u), k>=k_min>0

The intercept and slope are unrestricted unknowns, fixed through the three-readout experiment (they may differ across rival worlds); each additive error lies in [-eps,eps]. Choose -U,0,+U, U>0, and C=y(-U)-2*y(0)+y(U). Under H0, C is in [-4eps,4eps]. Under H1, C>=2*k_min*U^2-4eps. These sets are disjoint iff k_min*U^2>4eps. In that regime any cut strictly between the two boundaries gives guaranteed discrimination. This is a design equation: if safe excitation amplitude U is too small, improve precision or change the lawful model/contrast; repeated measurements with arbitrary coherent bounded errors alone do not necessarily reduce the bound.

Sharpness for these three readings and unrestricted nuisance: the affine nuisance subspace is precisely the kernel of C. At or below the boundary, choose H1 with k=k_min and two error vectors whose contrast difference cancels the curvature contrast (the achievable difference range is [-8eps,8eps]). The remaining difference has zero contrast, hence can be canceled by adjusting affine coefficients between worlds. Thus an identical complete readout is compatible with both rivals. Two distinct settings never distinguish these models with unrestricted affine nuisance, even without noise. The result is not global optimality over arbitrary numbers of settings or other readouts. If k can approach zero, no uniform positive margin at fixed finite amplitude exists. If b/a drift, heating or hysteresis changes the law, redesign the experiment or bound that additional effect; do not treat center-point curvature as proof of a particular microscopic mechanism.

### Related four-run interaction construction

For y(x,z)=b+a*x+c*z+d*x*z+e, x,z in {-1,+1}, the factorial contrast sum x*z*y equals 4d plus bounded error of magnitude <=4eps. It cancels intercept and both main effects. Distinguish d=0 from d>=d_min only if d_min>2eps for this contrast (under the full box and unrestricted main effects the boundary is sharp). In a fraction with x=z, the interaction is constant and aliases the intercept. An added independently settable factor or the full factorial breaks that aliasing. This shows why many measurements within a restricted configuration can be less useful than a new controllable degree of freedom. If these factors cannot actually vary independently, the full factorial is only a proposed construction, not an available experiment.

## Statistical and causal extension

For statistical hypotheses choose a predictive distribution or confidence/credible set with justified nuisance handling and predeclared decision rules. A separation in means alone says nothing about the probability of error without a distributional or concentration premise. For example, under independent normal paired differences with known SD sigma_D and desired positive difference delta, a one-sided fixed-sample z test at alpha has power >=1-beta at delta if n >= ((z_(1-alpha)+z_(1-beta))*sigma_D/delta)^2, rounded up (ordinary positive quantiles). This is a conditional model-based calculation; estimated variance, clustering, unknown effect, two-sided tests, sequential stopping and missingness alter it. No universal minimum replication count. Use sensitivity over defensible variance/effect values if inputs are missing.

For causal experiments define assignment unit and policy, intervention versions, observation window, estimand and interference assumptions; distinguish assignment effects from effects of received treatment. Blocking, randomization and paired designs can change dependence and bias. A simulator or fitted model is not evidence of exchangeability of real units. Do not invoke causal identification solely from treatment/outcome correlation or an idealized within-unit counterfactual pair that cannot actually be observed.
