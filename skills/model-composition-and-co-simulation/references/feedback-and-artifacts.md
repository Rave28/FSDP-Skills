# Feedback, emergent regimes, and communication artifacts

## Two locally stable subsystems

Let a>0,b>=0 and time in consistent units, x'= -a*x + b*y, y'= -a*y + sigma*b*x with sigma=+1 or -1. Each isolated component has damping -a. Positive feedback (sigma=+1) gives coupled eigenvalues -a+b and -a-b: asymptotically stable iff b<a, marginal if b=a, unstable if b>a. This is actual instability of the intended linear ODE, not a numerical artifact. Negative feedback (sigma=-1) gives eigenvalues -a +/- i*b; the exact flow is a rotation with norm multiplier exp(-a*h), so it decays for all h>0. The quadratic norm satisfies d(x^2+y^2)/dt=-2a*(x^2+y^2).

If each local simulator solves its scalar ODE exactly for a communication step h while holding the neighbor input at the snapshot, with q=exp(-a*h) and r=b/a, the actual Jacobi coupling map is

    M = [[q, r*(1-q)], [sigma*r*(1-q), q]].

For positive feedback the spectral radius is q+r*(1-q); its stability classification agrees with the intended model, though trajectory accuracy need not. For negative feedback, M is scaled orthogonal and its squared radius is

    rho^2=q^2+r^2*(1-q)^2.

For 0<q<1, stability is equivalent to q>(r^2-1)/(r^2+1). If r<=1 this always holds. For r>1, the sharp communication-step boundary is

    h_crit=(1/a)*ln((r^2+1)/(r^2-1)).

At equality the negative-feedback map is marginal; larger h makes it unstable, although the true continuous model is stable. The helper takes rational q directly, giving exact classifications; time conversion through log is analytical/approximate, not exact rational input. For a=1,b=3,q=1/2 (h=ln 2), actual continuous norm factor is 1/2, while local-exact held-input coupling has rho^2=5/2>1. For q=9/10 it is stable; for q=4/5 it is marginal. Switching the physical coupling sign gives a genuinely unstable model with growing eigenmode. Distinguish that physical parameter change from a numerical step change. For equal fixed physical horizon T, compare multiple communication steps h=T/N, not N steps at different T. Refinement may resolve the artifact but does not validate the physical equation.

## General coupled dynamics

Construct a joint Jacobian at an admitted equilibrium from the actual interconnection and local derivatives, including algebraic constraint reduction if applicable. For a continuous linearized ODE use appropriate eigenvalue real parts; for a discrete map use spectral radius and check marginal/Jordan behavior. Linearization at one state does not establish global nonlinear stability. Coupling-induced oscillation, bifurcation or switching can be a real property; verify it in the intended model with continuation, independent solver/refinement and a discriminating premise or experiment when warranted. Energy inequalities, positivity and invariants can complement spectral analysis; none individually implies fidelity. For passive power components check boundary conditions and exact work balance. For uncertain or multi-clock systems do not infer stability of all switching sequences from stability of individual modes. Use an appropriate common-storage or robust switched-system result with its assumptions.
