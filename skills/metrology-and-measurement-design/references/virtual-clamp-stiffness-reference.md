# Mixed-state reciprocity and virtual-clamp stiffness referencing

## Scope and target

Identify a change in a specified scalar stiffness, not arbitrary damage location, strength, remaining life or safety. Use a fixed-coordinate, reciprocal, linear quasistatic model with symmetric positive definite stiffness K_s. Constant but unknown operating loads may differ between epochs; force-increment tests or qualified reversal within each configuration remove them. The actual tangent law must stay fixed during each increment. Preload-dependent geometric stiffness, contact changes, hysteresis, follower loads, uncertain geometry and moving constraint subspaces need separate models. No assumption of safety follows from this analysis.

Admit K_1-K_0 = delta*a*a^T + U D U^T, where a is a fixed local deformation mode (e.g. relative axial displacement), U contains known support force/motion modes, D is unknown symmetric, and all other stiffness contributions are unchanged. All units and port normalization are fixed. A reference q adds the realized tangent matrix q*a*a^T; an installed spring's catalog stiffness alone does not establish this. No change to the local mode or off-target physics is allowed without independent bounds.

## 1. Mixed-state reciprocal contrast

For accessible collocated force/displacement ports P, measure H_s=P^T K_s^-1 P. Also measure local extension responses v_s^T=a^T K_s^-1 P and support motions W_s=U^T K_s^-1 P; actual calibration is needed for these channels. The exact inverse identity gives

    H_0-H_1 = delta*v_0*v_1^T + W_0^T D W_1.

This is finite, not a small-damage approximation. If W_0 p=0 and (p^T v_0)(v_1^T q) != 0, recover delta from p^T(H_0-H_1)q divided by that product. The other epoch need not be neutral. A synthetic p formed by postprocessing response columns is legitimate under linear superposition; check actual allowed force histories before requiring its physical application. An unknown load varying with the probe is not canceled.

If D=sum_l d_l D_l with known symmetric modes D_l, form M_l=W_0^T D_l W_1 and V=v_0*v_1^T. On the acquired entries, any weights Z with <Z,V>=1 and <Z,M_l>=0 recover delta by <Z,H_0-H_1>. This exists iff acquired V lies outside the span of acquired nuisance columns. Use actual acquired entries, not automatically all matrix entries. This criterion is necessary and sufficient for a linear decoder of this reduced equation with free coefficients; failure alone is not a physical compatible-world proof. Independent support changes may permit cancellation even when neither W_s has a nontrivial kernel. Unknown cross-support coupling can destroy that certificate. In the special case a in span(U) and D arbitrary symmetric, delta can be absorbed into D exactly, even with complete stiffness measurements.

For weights built on measured responses, bound every projected product perturbation using |xy-xhat*yhat| <= |xhat| e_y + |yhat| e_x + e_x e_y. Let e_A bound the target normalization error, e_N bound the measured compliance-difference contrast error, and e_l bound residual nuisance loading. If |d_l| <= B_l is independently admitted, Nhat=<Z,Hhat0-Hhat1>, then

    delta = (Nhat+eta)/(1+zeta),
    |eta| <= e_N + sum_l B_l e_l, |zeta| <= e_A.

Require e_A<1 and take extrema over the rectangular numerator/denominator enclosure (outer, not generally sharp). If uncertain nuisance leakage is nonzero and no coefficient bound exists, do not certify. Keep shared primitive errors if available. Off-model DeltaK can be included through the reciprocal product with independently bounded displacement modes; a fit residual is not a bound on all hidden changes.

## 2. Virtual clamp from measured port responses

When both conjugate force and displacement ports for U are accessible, collect the small matrix H=[f,U]^T K^-1 [f,U] at a remote force/readout port f. Write H=[[A,B],[C,E]]. With independent U and SPD K, E is invertible. A unit remote load with compensation U w, w=-E^-1 C, produces zero incremental U^T displacement. Therefore

    h_c=A-B E^-1 C.

If Z spans ker(U^T), constrained compliance operator C_c=Z*(Z^T K Z)^-1*Z^T, and h_c=f^T C_c f. This holds even for a nonorthonormal full-rank basis Z. Projecting U D U^T into this subspace gives zero. Consequently arbitrary support stiffness and coupling changes within the admitted U subspace disappear; no physical clamping, full structural model or knowledge of D is required. The same fixed U subspace must include all changing support modes. If actual supports change geometry, permit slip, or cannot be independently actuated/read, check the model/access rather than claiming cancellation. Use section 1 for a distinct partial-access route.

Independent unknown port gains/mixing are allowed in the exact identity: if observed differential Htilde=diag(g,L) H diag(fscale,R), with L,R invertible support-only transformations and g*fscale>0, its Schur complement equals g*fscale*h_c. L,R may differ between configurations; they must be consistent across the columns/rows of each acquired matrix. Remote-support mixing and additive errors in the raw matrix are not canceled by this theorem. Remove operating offsets by appropriate force increments; do not assume arbitrary matrix offsets cancel. A further common affine transform of the scalar effective readout is handled below.

For a measured matrix with hard absolute entry error e, let M=||Ehat^-1||_infty, b=||Bhat||_1, c=||Chat||_infty, r=number of support ports, rho=M*r*e. Require rho<1, M'=M/(1-rho). By the resolvent identity and expansion of B E^-1 C, a sound outer radius around measured h_c is

    e_h=e+r*e*M'*(c+e)+b*M*M'*r*e*(c+e)+b*M*e.

This works for nonsymmetric raw matrices with admitted entry bounds, including separate support calibration transformations. It can be conservative; use sharper shared-error bounds if actually available. No inference when inverse separation fails. For symmetric calibrated data, additional structure can improve bounds; this helper does not optimize over joint SPD constraints.

## 3. Local reference without measuring local strain

Assume the reference can be applied to the same local deformation mode a, but there is no local strain sensor. At epoch s define h_s=a^T C_cs a>0, v_s=f^T C_cs a. Sherman-Morrison on ker(U^T) gives

    Hc_s(q)=Hc_s(0)-q*v_s^2/(1+q*h_s).

Local stiffness inverse compliance kappa_s=1/h_s is not generally the isolated element stiffness; other unchanged paths contribute to it. If only delta*a*a^T remains after projection, h_1=h_0/(1+delta*h_0), hence kappa_1-kappa_0=delta exactly. Positivity requires 1+delta*h_0>0. If a vanishes on the constrained subspace or remote sensitivity v_s=0, the reference is invisible. Do not divide by zero or use an unobservable port.

Take three configurations q=0,q1,q2 with 0<q1<q2. Within each epoch, effective readings y_s(q)=g_s Hc_s(q)+b_s share g_s>0 and b_s. Define R_i=y_s(0)-y_s(q_i)>0. Then

    q_i/R_i = (1+q_i*h_s)/(g_s*v_s^2),
    kappa_s = q1*q2*(R2-R1)/(q2*R1-q1*R2).

The ratio of intercept to slope identifies kappa_s with unknown scale and offset, and delta=kappa_1-kappa_0 even when the affine calibration changes between epochs. Six configurations (three per epoch). Support stiffness and support-channel transformations can differ across configurations if their projection assumptions hold. Remote sensitivity and calibration must be stable within each triplet after virtual clamping. Positive reference differences and nonzero curvature are indispensable. Two distinct positive reference levels supply more than a single substitution: in this unrestricted affine readout class, one substitution cannot distinguish kappa=2 from kappa=6 with y(0)=10,y(2)=8. For instance y(q)=6+8/(2+q) and y(q)=2+48/(6+q) both fit; both can be realized by a positive scalar spring response and admitted affine readout. A direct local-port test or more calibration information may avoid this obstruction.

If the remote affine calibration is identical across epochs, use only base triplet and changed q=0, four configurations. With D0=y0(0)-y1(0),

    delta = D0*q1*q2*(R2-R1) /
            ((q2-q1)*R1*R2-D0*(q2*R1-q1*R2)).

Require positive denominator and separated reference. This is exact with the same remote affine calibration across all four effective readouts. The short design can fail badly with calibration drift; do not trade the assumption for fewer readings silently.

For bounded errors on the three effective readings, both the numerator and denominator of kappa are affine in those readings. Require the full box to give R1>0, R2-R1>0 and q2*R1-q1*R2>0; then fractional-linear extrema occur at its vertices, giving exact interval on that box. Subtract the two epoch intervals for independent boxes. When actual references share one positive multiplicative calibration factor lambda in [l,u], kappa and delta scale by lambda; multiply the *difference interval* by that common factor, including negative targets. Do not treat independent or reinstallation-dependent reference errors as a common scale. The effective boxes from raw Schur bounds are generally outer for the physical data, even if the fractional-linear step is exact.

## 4. Numerical/physical witnesses and limits

Five scalar translational DOFs, series internal springs (0,1)=100, (1,2)=100, (2,3)=200, (3,4)=20 N/mm. Ground springs at 0,4 are (40,70) in epoch 0 and (100,30) in epoch 1. Target (1,2) changes from 100 to 70. Remote load/read at 3; support force/read at 0,4. Uncontrolled remote compliance falls from 0.028125 to 0.0266990291 mm/N, misleading apparent stiffness rise +1.8989899 N/mm. Clamped local inverse compliances 115.3846154 and 85.3846154 N/mm recover -30, not either element's absolute stiffness. Support actuator and sensor gains [4,5], [2,3] and remote product 1 then 1.2. Common q scale error +/-0.5%, raw entry error 1e-6 mm/N. With q1=100,q2=500, nominal record conditional outer delta interval [-31.38173144,-28.63185421]. With q1=75,q2=500, narrowest width in 190 pairs on 25..500 grid [-31.33948933,-28.67387577]. These are synthetic admitted errors, not instrument specifications or achieved precision. More reference stiffness is not universally better; verify attachment, strain/force capacity, conditioning and actual uncertainty. Short estimator misapplied across gain drift gives -59.68688845 N/mm.

For an independent-support contrast without support actuation, six scalar DOFs with internal edges (0,2)=100,(1,3)=100,(2,3)=100,(2,4)=150,(3,5)=150,(4,5)=50 N/mm; ground springs at 0 and 1 change 40->100 and 70->30, target (2,3) 100->70. Probe ports 4,5 and read target extension plus both support motions. Both W matrices invertible. Acquired entries (00),(01),(11) of H have full rank for the target and two diagonal support modes. Weights approximately (29028.6,-63584.2,36203.5) (exact values in research results; these approximations are not used for the certificate). With 1e-6 mm/N error on each H,v,W entry and |d_i|<=100 N/mm, outer interval [-30.76267232,-29.23846214]. Additional symmetric support coupling spans all three acquired coordinates; the diagonal-specific certificate cannot be used unchanged. This second example uses different access opportunities, not a fair method-superiority comparison against the first.

Passive one-port obstruction: two series springs k,s with H=1/k+1/s. Baseline k=s=100. Observed H=1/40 after change is consistent with (k,s)=(200/3,100) or (100,200/3). All static one-port responses agree; true target changes differ. No more repetitions resolve that under the stated access. An unrestricted unmodeled stiffness term proportional to a*a^T is fundamentally indistinguishable from target change. Neither method establishes strength, damage cause, safety, or field validation. Check independent load invariance, realized local reference, support completeness, actual quasistatic settling and differential calibration on a suitable small reference structure before any physical claim.

## 5. Optional exact helper

`python -B scripts/virtual_clamp.py examples/virtual-clamp.json` implements small rational matrix Schur complements, uniform raw-entry outer radii, and six-configuration triplet-box certification with a common reference-scale interval. Input mode `epochs` requires q1,q2 (positive rational strings), reference_scale=[lo,hi] and two epochs each containing matrices=[H(0),H(q1),H(q2)], entry_radii=[e0,e1,e2]. The remote port is first; subsequent rows and columns are support ports. Matrices 1..17 ports; rational strings or integers only (no JSON floats). `mode: short` requires q1,q2,readings=[base0,baseq1,baseq2,changed0] and returns the conditional exact four-configuration answer (no noise certificate in this mode). Explicit refusal on weak reference, singular block, invalid input or unseparated denominator. Exact arithmetic does not qualify the model or instruments. The mixed-state tensor decoder is an analytical operation with a reproduction witness, not implemented in this CLI. All test inputs and units remain conditional. See also block-normalized contrasts and coded coefficient references for alternative mechanisms; no need to run every tool.

## Research relationship

The prior local-flexibility method of Reynders and De Roeck (2010, DOI 10.1016/j.jsv.2009.04.026) uses virtual loads and deformation ratios for local stiffness change. Nguyen and Truong (2014, DOI 10.1111/str.12105) discuss virtual fields and uncertain traction distributions. Yan and Golinval (2005, DOI 10.1016/j.engstruct.2005.04.017) use flexibility/stiffness changes for localization. The inverse identity, Schur complement and Sherman-Morrison update are established mathematics. The present scoped construction combines cross-epoch reciprocity, actual support-port elimination, rank-one reference curvature and shared calibration bounds; no exhaustive novelty or experimental advantage claim.
