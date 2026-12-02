# Reciprocal memory: proof and constructive limits

Let x in R^p, z in R^n, x'=-Ax+B^Tz+u, z'=Bx-Dz. Real symmetric A,D, D positive definite, and Schur complement S=A-B^T D^-1 B >= alpha I, alpha>=0. Thus L=[[A,-B^T],[-B,D]] is PSD. Orthogonally decompose the hidden space into invariant blocks of D. All subsequent results also work for one block. Let Q_g be orthonormal with range containing C_g=D_g^-1 B_g; Q is the block concatenation. Reduced Dr=Q^TDQ, Br=Q^TB and Lr is the congruence of L by diag(I,Q). Projection of a block is a model reduction, not by itself a physical state aggregation.

## Exact memory and minimal order

For arbitrary z0 the eliminated term is B^T exp(-Dt) z0 + integral from 0 to t of K(t-v)x(v)dv, K(t)=B^T exp(-Dt)B. Zero initial states are required for the transfer error claim. If two initial hidden states at the same x,u have B^T(z1-z2) nonzero, exact memoryless autonomous closure is impossible on that admitted state space. A constrained invariant manifold is a different regime. For symmetric D with spectral projectors P_lambda, the transfer H(s)=sum_lambda B^TP_lambda B/(s+lambda). Each active residue is PSD. A minimal exact linear realization has dimension sum_lambda rank(B^TP_lambda B): each distinct pole's residue rank cannot exceed the dimension of its corresponding generalized eigenspace, and factorizing PSD residues provides a realization of precisely that size. Matching H is necessary to match the full zero-state x transfer, since G(s)=(sI+A-H(s))^-1. This is not a lower bound on approximate reduction or on nonlinear realizations of restricted inputs.

## Two moments and neutral modes

C=Q Cr with Cr=Dr^-1 Br. Thus H(0)=B^TC=Br^TCr=Hr(0); -H'(0)=C^TC=Cr^TCr=-Hr'(0). Equivalently the zeroth and first time moments of K agree. Damping and symmetry of Lr follow by congruence. All null vectors of L are (v,D^-1 B v) with v in ker S, and lie in the projection subspace. There are no extra reduced null vectors because L is PSD: zero quadratic energy implies L applied to the lifted vector is zero. Orthogonal projection preserves the original zero-mode residue of the port transfer. For a conserved linear functional associated with such a null vector w, w^T state changes only by w_x^T u; with projected initial condition the reduced functional is exactly equal. Other invariants/positivity constraints need separate proof.

## Residual identity and error bound

In a block, M=D+sI, Z=M^-1 B, Zr=Q(Dr+sI)^-1 Br, R=B-MZr. Galerkin Q^TR=0. By symmetry over the complex numbers, H-Hr=R^T M^-1 R (ordinary transpose, not conjugate). Because C=D^-1B=QCr,

R=s (DQ-QDr)(Dr+sI)^-1 Cr.

Let ell be the smallest hidden rate (or any proven positive lower bound), kappa=||(I-QQ^T)DQ||_2, c=||C||_2. Then for s=i omega:

||H-Hr||_2 <= kappa^2 c^2 omega^2/(ell^2+omega^2)^(3/2).

The real part of v* (i omega I+A-H(i omega)) v for unit complex v is at least alpha; its imaginary part has sign omega and magnitude at least |omega|, since all hidden residues are PSD. The same holds for Hr, using the matched H(0). Thus ||G||,||Gr|| <= 1/sqrt(alpha^2+omega^2) for omega!=0. The resolvent identity gives

||G-Gr|| <= sum_g kappa_g^2 c_g^2 omega^2 / [(ell_g^2+omega^2)^(3/2)(alpha^2+omega^2)].

When alpha=0 this is bounded by sum kappa_g^2 c_g^2/ell_g^3. The individual transfers may have simple poles at zero, but identical zero-mode residues cancel in their difference. Both original and reduced state matrices are symmetric PSD, so no other imaginary-axis poles occur; the difference is a stable strictly proper transfer. Plancherel therefore bounds the infinite-horizon zero-state output error in L2 for u in L2 by that constant times ||u||_L2. For alpha>0 one may use the smaller of 1/ell^3 and 2/(3 sqrt(3) ell alpha^2) in each summand: maximizing w^2/(ell^2+w^2)^(3/2) gives the latter coefficient before division by alpha^2. The rational helper safely replaces 2/(3 sqrt(3)) by 2/5 and operator norms by exact upper bounds. No pointwise error, relative error, arbitrary hidden initial-state bound, or field certificate follows from this argument.

## Exact implementation without irrational orthogonal bases

Use independent columns V of C, mass M=V^T V, Dv=V^T D V, Bv=V^T B. Then H_r(s)=Bv^T(Dv+sM)^-1 Bv. Let P=V M^-1 V^T. The squared Frobenius norm of (I-P)DQ for any orthonormal basis of span V equals tr[M^-1(V^TD^2V-Dv M^-1 Dv)]. Both this quantity and (lambda_max-lambda_min)^2/4 bound kappa^2; take their minimum. Bound c^2 by tr(C^TC). All rational computations are exact for supplied rational data. An arbitrary numerical spectral decomposition is not thereby exact.

## Physical star aggregation

For a thermal star with central capacity c0 and hidden capacities ci>0, conductances gi>0 and no other hidden coupling/loss, mass-normalize coordinates x=sqrt(c0) T0, zi=sqrt(ci) Ti. Then D_i=gi/ci, B_i=gi/sqrt(c0 ci), A=sum gi/c0. For any group, C_i=sqrt(ci/c0) and its static subspace is one-dimensional. In physical coordinates the retained group temperature is the capacity-weighted mean, with capacity sum ci and conductance sum gi. This conserves total thermal energy exactly and matches the equilibrium and first memory moment; different initial hidden temperatures can still change the initial port derivative. For unit capacities and conductances 1,2,3, x'= -6x+6m+u, 3m'=6(x-m). Total heat x+3m is conserved under u=0. Under persistent unit input, both full and reduced systems asymptotically heat at rate 1/4; the static-only x'=u erroneously heats at rate 1. Persistent forcing is not L2; this slope statement follows from the preserved neutral eigenprojection, not the L2 bound.

## Partition construction

For contiguous groups after sorting diagonal rates, let r(i,j) be rank(C rows i..j) and e(i,j) the exact width-based certificate contribution (width^2/4)*||C||_F^2 times min(ell^-3, 2/(5 ell alpha^2)) when alpha>0, else ell^-3. Dynamic programming F(j,r)=min_i [F(i,r-r(i,j))+e(i,j)], F(0,0)=0, finds the minimum additive width certificate for a fixed total hidden dimension. Choose the smallest r with F(n,r)<=tolerance. This is optimal only for this declared finite family and conservative certificate, not minimal true approximation error. The separate refined residual certificate may be smaller. Use actual spectral invariance and check the complete model's margin before computing the partition.
