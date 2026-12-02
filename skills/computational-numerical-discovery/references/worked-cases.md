# Worked cases: numerical discoveries and the scope of their laws

These are exposed mathematical development examples. They use established mathematics, not claims of new global scientific priority or measured prompting advantage.

## A. False period doubling in forward Euler

The normalized logistic ODE dx/dt=a*x*(1-x), a>0, has exact positive solution x(t)=1/[1+(1/x0-1)exp(-a*t)] for x0>0. It converges monotonically to 1 (or stays there) and has no nonconstant positive periodic orbit. Forward Euler with step h>0 has discrete map F_r(x)=x+r*x*(1-x), r=a*h. Equilibrium 1 has derivative 1-r, so it is locally attracting for 0<r<2 and linearly unstable for r>2; at r=2 the multiplier is -1 and this linear test is inconclusive. For r>2, the two distinct points

    x_-/+ = (r+2 -/+ sqrt(r^2-4))/(2*r)

form a two-cycle: substitute either into F_r to get the other. Alternatively solve F_r(F_r(x))-x=0 after factoring out the fixed point factors. Their multiplier product equals 5-r^2, so the cycle is locally attracting for 2<r<sqrt(6), and linearly unstable for r>sqrt(6); the boundary cases need separate analysis. This does not say every initial condition converges to it. In this interval the cycle is an actual property of the numerical map, not of the ODE. Its boundary in physical parameters is a=2/h, which moves with h; at fixed a it disappears as h shrinks below 2/a. The same r gives identical discrete iterates for any a,h with that product and the same initial x. Compare exact flow at matched physical times. The proof explicitly resolves the rival explanation. Numerical demonstrations use initial x=0.2 and 2500 iterations in this interval; local attraction is proved independently, not inferred solely from the run.

Source connection: Griffiths, Sweby and Yee, IMA J. Numer. Anal. 12 (1992), DOI 10.1093/imanum/12.3.319, investigates spurious asymptotic solutions of Runge-Kutta discretizations, including this logistic mechanism. The derivation here is elementary and local to this map.

## B. Discover a modified invariant and then use it correctly

For the harmonic oscillator q'=p, p'=-q, ordinary energy E=q^2+p^2 is constant. Symplectic Euler with momentum update first is p_+=p-h*q, q_+=q+h*p_+. The exact discrete invariant is

    I_h(q,p)=q^2+p^2-h*q*p.

Substitute q_+=q+h*p_+ into I_h(q_+,p_+): it becomes q^2+h*q*p_+ + p_+^2. Substituting p_+=p-h*q yields q^2+p^2-h*q*p. Hence it holds for all real q,p,h. Use the helper to propose this law from exact transitions before proving it. At one fixed h the features q*p and h*q*p are dependent. Vary h to discover the parameterized identity. The bundled h=1/2 and h=1 training yields the unique nontrivial kernel direction within the four selected monomials (1,0,1,-1); the independent-state holdout at three other h values has zero residual. The symbolic substitution establishes the actual global identity; the finite fit by itself does not.

Now lift the invariant into a stability statement only if it is positive definite. Complete the square:

    I_h = (q-h*p/2)^2 + (1-h^2/4)*p^2.

For 0<h<2, positive definiteness bounds the Euclidean state norm at every iterate for any fixed initial state. At h=2, I=(q-p)^2 is only semidefinite; (q,p)=(1,0) gives squared Euclidean norms 1,13,41,85,... while I remains 1. For h>2 the quadratic form is indefinite. The update matrix [[1-h^2,h],[-h,1]] has determinant 1 and trace 2-h^2; at h>2 its real reciprocal eigenvalues have one modulus >1, giving unstable directions. The invariant persists for every h. Thus discovery of an invariant does not prove stability; its geometry determines the extra conclusion. Ordinary explicit Euler instead maps (q,p)->(q+h*p,p-h*q) and E_+=(1+h^2)E, proving energy growth for h!=0 away from zero. Both cases concern the numerical update, not a new physical oscillator law. At h=0 the map is identity and every function is invariant. For a different update order the cross-term changes.

## C. Expose a hidden sign regime

For two exact positive endpoint values g(0)=g(4)=1 with a justified L=1, both g=1 and g=1-min(x,4-x) are compatible. The latter has a negative interior interval. Derive sharp envelopes from the actual interval observations, not from a smooth interpolating plot. A sample at x=2 can distinguish these particular rival functions; it does not alone decide every admissible function. At exact g(2)=1 the unresolved lower bound is zero; sampling at 1 and 3 with value 1 resolves strict positivity on the full domain. See parameter-envelopes.md for the proof and limitations.

## D. Numerical conjecture is not a universal law

For every finite set of scalar sample points x_i, a candidate f(x) and f(x)+c*product_i(x-x_i) agree at all samples for any c, while differing elsewhere if c!=0. A finite comparison cannot rule out arbitrary functions without an admitted library or mathematical assumptions. This is a reason to seek new regimes and proofs, not to reject a useful candidate. The analogous numerical refinement counterexample is a shared fixed bias plus a correctly shrinking discretization error; see refinement.md. Preserve the original exact mathematical result if a widened model fails.
