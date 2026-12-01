# Centered minimax observation design (v2.14)

Use this optional operation when a new, fixed scalar measurement must reduce the worst possible absolute error of a scalar target, and the *current* compatible state set is known, convex, compact and centrally symmetric. Do not assume symmetry merely because individual error bars are symmetric: a noncentral existing record, positivity, unequal bounds, preparation or nonlinear constraints can destroy it. Prefer a direct inference when enough is already known.

## Exact center-fiber reduction

Work in deviations x from a known center x0. Let C=-C be the nonempty compact convex deviation set, target t0+c*x, and new scalar record y=h*x+e after subtracting the known readout offset h*x0. Assume every x in C can be paired with every e in [-eta,eta]. For any compatible pair of states x,z at the same observed y, d=(x-z)/2 belongs to C by convexity and symmetry, and |h*d|<=eta by subtracting the two readout equations. Thus half their target difference is bounded by

    R(h,eta) = max { c*d : d in C, |h*d| <= eta }.

The absolute value has the same maximum because the feasible set is symmetric. Conversely a maximizing d and -d are both in C and can produce y=0 using e=-h*d and e=+h*d respectively. The maximum compatible target diameter across all possible y is exactly 2R. The midpoint of each nonempty target fiber attains uniform error R, and no deterministic estimator (including nonlinear estimators) can do better: at the shared center reading one of the two errors must be at least R. An inconsistent off-center reading must still be rejected when reporting data-conditioned inference. This is a deterministic worst-case error, not a probability or a noise variance.

For asymmetric or nonconvex sets, compute a genuine two-world difference set (or label the conservative enlargement). Centering around a convenient nominal point does not make an asymmetric compatible set symmetric. For state-changing measurement, joint nuisance across stages, correlated prior/new errors or uncertain h, rederive the joint feasible relation. This result compares fixed offered sensors; it does not certify their physical feasibility or general adaptive design optimality.

## Two-band exact certificates and an optimal affine estimator

For the concrete domain C={x: |x_i|<=r_i, |a*x|<=delta}, delta>=0 and eta>=0, all inputs finite rational and r_i>=0, write the certificate

    D(lambda,mu) = delta |lambda| + eta |mu| + sum_i r_i |c_i-lambda a_i-mu h_i|.

It bounds c*d for all admissible d at the common center record. The linear program for the maximum has a nonempty compact feasible set, so exact LP duality gives R=min D. In detail, split lambda and mu into positive and negative multipliers for the two pairs of slab inequalities; eliminate the box multipliers by maximizing each residual coefficient on its box. This is exactly the ordinary LP dual. Zero-width bands and redundant constraints are allowed.

The objective D is affine on each closed cell cut by lambda=0, mu=0 and lambda a_i+mu h_i=c_i for nonzero (a_i,h_i). The axes make all cells pointed. A minimizing cell contains a minimizing vertex (a finite attained affine optimum on a pointed polyhedron has a vertex optimum). Hence evaluate pair intersections, including the origin, exactly; no numerical tolerance or coefficient grid is needed. A maximizing primal vertex has at most two coordinates not at a box bound: otherwise the active slab rows cannot have full rank on those coordinates. Enumerate at most two free coordinates and the corresponding independent active slabs. Require exact equality of an attained feasible objective and D; fail rather than assert a certificate if they disagree. This also directly verifies any returned certificate without trusting the optimization argument.

There is an additional constructive consequence: the affine estimator

    t_hat(y) = t0 + mu * (y_actual - h*x0)

with the minimizing mu already achieves the global minimax radius, because |c*x-mu(h*x+e)| <= D(lambda,mu) by the same residual decomposition. The two-world lower bound applies even to nonlinear estimators. This does not make this estimator pointwise minimax at every observed record. Use midpoint inference if observation-specific precision is needed.

`scripts/centered_sensor_design.py --input examples/centered-sensor-design.json` compares 1..32 offered scalar rows (each with its own nonnegative hard error bound), dimension 1..8. JSON keys: radii, a, delta, c, candidates (name -> [row,error bound]). Use exact integers or rational strings; inputs are deviations, not raw readings. It returns no-read baseline, every offered radius and matching primal/dual witness, all best offered labels and whether there is strict improvement over no read. Witness d and -d with the returned opposite errors have the same central observation. If the baseline already meets the required tolerance, an additional sensor is optional. Do not rank physical designs by the radius alone when eligibility, timing or other objectives differ.

## Worked family: a noisy complementary measurement can beat a perfect component

Let three deviations lie in [-1,1] and satisfy |x1+x2+x3|<=delta, with 0<=delta<=1. Target x1. Compare exact component hA=(0,1,0), exact contrast hB=(1,-1,0), and complementary aggregate hC=(0,1,1) with error eta. Then

    R_A = 1
    R_B = (1+delta)/2
    R_C = min(1,delta+eta).

A: d=(1,0,-1) is an admissible central alias. B: d1=d2, |2d1+d3|<=delta, so d1<=(1+delta)/2; equality at d=((1+delta)/2,(1+delta)/2,-1). C: |d1|<=delta+eta and <=1. Choose d1=min(1,delta+eta) and d2+d3=-min(eta,d1), attainable by splitting the sum across the two bounded coordinates (choose equal halves); then |sum d|<=delta. These witnesses prove sharpness. For delta<1, C strictly beats B iff eta<(1-delta)/2; tie at the boundary. For delta=1 the component and contrast already have radius 1 and C ties. When delta+eta>=1 no new benefit from C is guaranteed. For exact conservation and eta=1/4, radii are 1, 1/2 and 1/4. C can estimate x1 by minus the measured complementary sum without separately reconstructing x2,x3.

This is a scientific construction, not an instrument observation. A sensor that directly measures x1, a better calibration or another feasible channel may change the offered optimum. No absolute novelty claim or model-benefit comparison. The exact oracle checks and legacy tests are development evidence only. Reuse the Target First Inference aggregate certificate for one-band conditional inference when applicable; the new helper owns the prospective uniform-error comparison, not the general inverse problem.
