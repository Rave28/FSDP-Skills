# Reference substitution with matched time moments

## 1. General construction

Let stable reference levels L<H and a stable unknown sample X be measured on one device at selected instants t_i. Model the indicated reading as y_i=g(t_i)x_group+b(t_i)+e_i. Gain g and offset b are shared by groups, not group-specific, and depend only on time within the acquisition block. They may both be unknown polynomials of degree at most d. For each of the three groups construct normalized weights on that group's readings, sum 1, so all groups have the same moments m_k=sum_i w_i t_i^k for k=1..d. Nonnegative weights permit averaging without sign amplification. Then the ideal group averages are R_j=G x_j+B, where G=sum_k g_k m_k and B=sum_k b_k m_k (m_0=1). Hence, with exact known references and G !=0,

    X = L + (H-L)*(R_T-R_L)/(R_H-R_L).

This cancels both unknown functions within the declared polynomial family, not just additive offset. Physical assumptions: sample and references stable; same measurement mapping, gain/offset, units, known timings and valid reference levels; no unmodeled group-dependent loading or memory. A vanishing effective gain destroys identification. For errors, preserve all shared primitives across both contrasts. If L,H have uncertainty, propagate the joint reference relation too; the simple normalized formula uses exact L,H.

For nonnegative weights, put moment vector m(t)=(t,t^2,...,t^d). A feasible common moment exists iff the convex hulls of the three groups' moment vectors have a common point. Necessity follows from convex combinations; sufficiency follows by choosing barycentric weights from each hull representation. This gives a constructive schedule search: select feasible distinct times and assignments, solve linear feasibility of shared moments and normalized nonnegative weights, then compare noise, duration and residual drift. Empty intersection rules out nonnegative matching for that offered schedule and degree, not every measurement design. Signed weights enlarge the affine spaces but can amplify errors. Do not assume an algebraically feasible time schedule can be executed with actual switching/settling. For time-window averages use actual moments of integration kernels, not nominal timestamps.

## 2. Five readings cancel affine gain and offset

At times -2,-1,0,1,2 (in consistent time units), use L,T,H,T,L. Group averages are (y_0+y_4)/2, y_2, (y_1+y_3)/2, respectively. All have moment m_1=0. This works even when gain and offset both drift linearly; g(0) must be nonzero. Normalize L=0,H=1, X=.6, choose g=10 and b(t)=20+3t, producing [14,23,30,29,26]. Then numerator N=6, denominator D=10. Two contrasts are

    w_N=(-1/2,1/2,0,1/2,-1/2)
    w_D=(-1/2,0,1,0,-1/2).

Both share the low-reference readings. For observed readings as above, let each additive correction be independently variable in [-.1,.1] (admissible box, no probability). The corrected D is in [9.8,10.2]. For r in [0,1], ||w_N-r*w_D||_1=2. The exact endpoint equations N-rD=+/- .2 give [0.58,0.62], both inside [0,1]. Treating the separately projected N,D bounds as an independent rectangle gives [5.8/10.2,6.2/9.8]=[29/51,31/49], unnecessarily wide. Endpoint witnesses from `examples/shared_ratio.json` are exact over the box. A restriction on full-record consistency or physical X may narrow the result further; these examples do not impose such restrictions.

If the normalized error requirement is delta, and the observed ratio r0 and r0 +/- delta lie in [0,1], the bound test succeeds under affine drift and uniform reading bounds eps provided 2 eps <= D*delta and D>2 eps. For prospective design with exact references, a true effective reference separation G>=Gmin>0 and true X normalized in [0,1], observed D>=Gmin-2 eps. Since Nobs-X*Dobs is bounded by 2 eps, an absolute normalized error <=delta follows from eps<=Gmin*delta/[2(1+delta)]. For physical X multiply normalized error by |H-L|. This is one sufficient prospective bound, not an optimal instrument specification or a measured sensor error. Additional error sources need their own projections. For the observed D=10 and delta=.02, per-read eps=.1 meets the conditional band; prospective Gmin=10 yields eps<=5/51 (~.09804).

A useful extra residual in the five-reading block is (y_3-y_1)-(y_4-y_0)/2 when gain is constant and offset affine. Under affine varying gain this residual can be nonzero and reflects differential gain times sample/reference levels, not necessarily a defect. Do not treat it as an affine-gain invariant. A symmetry-only check can miss quadratic gain: if g(t)=10+k*t^2 and b is constant, the T average uses gain 10+k while H uses 10. The normalized answer is X*(10+k)/10, yet the antisymmetric residual is zero. This is a rival model that shows why a new design is needed.

## 3. Nine readings cancel quadratic gain and offset

Use equally spaced t=-4,-3,-2,-1,0,1,2,3,4 and assignment T,L,H,L,T,L,H,L,T. Choose weights:

| Group | Times | Weights |
|---|---|---|
| L | -3,-1,1,3 | 3/16,5/16,5/16,3/16 |
| H | -2,2 | 1/2,1/2 |
| T | -4,0,4 | 1/8,3/4,1/8 |

Each group has m_0=1,m_1=0,m_2=4. Both g(t) and b(t) may be arbitrary quadratics, with nonzero effective G=g_0+4g_2. For L=0,H=10,X=6, g(t)=2+t/10+t^2/20, b(t)=100+3t+t^2/2, the common effective gain is 2.2 and offset 102. Thus group averages are 102,124,115.2; the ratio recovers X=6 exactly. The independent development check evaluated 400 synthetic quadratic gain/offset models with varying reference and sample levels. This demonstrates a constructive schedule, not minimality, general physical applicability or worldwide novelty.

Under independent equal reading variance sigma^2, these weighted group averages have variance multipliers sum(w_i^2): L=17/64, H=1/2, T=19/32. They use disjoint readings; shared external effects still create covariance. The target weight 3/4 at the center can matter for noise. Longer duration may worsen higher-order drift, sample instability, switching or cost. Compare these consequences before choosing this schedule rather than the shorter one. If g/b are not polynomial, derive residual from justified bounds on higher derivatives or explicit rival models; a polynomial fit does not prove the drift class.

## 4. Transfer to real measurement

Possible domains include reference voltage substitution, comparator weighing, differential thermometry and optical/intensity measurements with stable reference levels. All require a physical forward map with common calibration and known support. A sensor response to real samples may be nonlinear or group dependent. Do not apply this schedule to a changing physical quantity or an instrument with uncontrolled hysteresis by assumption. The weighted moments are only one part of the design; check the actual timing, calibration and traceable reference chain.
