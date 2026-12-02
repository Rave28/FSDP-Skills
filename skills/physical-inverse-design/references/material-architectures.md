# Material architectures and attainable response

## Two-phase laminate inverse design

Use a laminate with two positive scalar conductivities k_A,k_B and B volume fraction x in [0,1]. Under ideal homogenization of parallel planar layers, perfect interfaces and aligned principal directions,

    K_parallel = (1-x) k_A + x k_B,
    K_normal = 1 / ((1-x)/k_A + x/k_B).

Parallel directions share gradient, normal direction shares flux in the steady idealization. These arithmetic and harmonic means arise from physically different arrangements. For anisotropy along chosen axes, first align the laminate normal and the desired low-conductivity axis. An off-axis or finite device requires the rotated tensor and its actual boundary conditions. A homogenized laminate law assumes adequate scale separation where used; it does not guarantee a finite layer pattern, contact resistance, or a particular surface-temperature field.

If k_B>k_A and desire K_parallel>=P and K_normal<=Q>0, intersect [0,1] with

    x >= (P-k_A)/(k_B-k_A),
    x <= (1/k_A-1/Q)/(1/k_A-1/k_B).

With k_A=1,k_B=9,P=5,Q=2, this gives [1/2,9/16]. x=1/2 yields (5,9/5). Raising P to 6 makes this family infeasible (requires x>=5/8). This is not impossibility for every other microstructure. Separate eigenvalue bounds need not describe jointly attainable tensors; use coupled variational bounds or construct a verified candidate when exploring general microstructures.

## Robust material uncertainty

For fixed x, both means are nondecreasing in each positive conductivity. If k_A in [a_l,a_h], k_B in [b_l,b_h], check lower requirements using (a_l,b_l) and upper requirements using (a_h,b_h). This is exact for a full joint box; an outer box is conservative for a smaller coupled uncertainty set. Replace harmonic constraints by inequalities on its positive reciprocal, and all become affine inequalities in x. Intersect them with [0,1]. Do not divide by a difference assumed positive: handle sign, zero coefficient, zero target and reversed phase order. The tool computes the exact feasible interval even when the material intervals overlap or the labels are reversed.

Example: a in [1,6/5], b in [9,10], K_parallel>=5, K_normal<=11/5. Lower condition gives x>=1/2; upper gives x<=125/242. x=1/2 gives parallel [5,28/5] and normal [9/5,15/7]. These are simultaneous full-box guarantees for the chosen x in the model. Manufacturing variation in x itself is not included; if actual fraction can be x+delta, require its entire justified interval to lie in the feasible fraction interval. If the resulting interval is empty, improve material tolerance, change target or architecture. Do not claim a nominal fraction is manufacturable at arbitrary precision.

## Mechanism distinction: anisotropy versus rectification

A fixed linear reciprocal two-terminal material/network has the same effective conductance when the two boundary potentials are swapped. Different geometric directions may have different effective conductivities; this anisotropy is not thermal rectification on the same two terminals. A requirement such as G_forward>=2 and G_reverse<=1 cannot be met under the same fixed linear reciprocal network and same boundary roles swapped. The variational proof is p -> 1-p. A nonlinear temperature-dependent mechanism, changing contact state or active element may escape the assumption, but does not by itself prove rectification; construct and validate the changed mechanism with the actual operating range and passivity/energy constraints.
