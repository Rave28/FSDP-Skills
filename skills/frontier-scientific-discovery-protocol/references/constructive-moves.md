# Constructive research moves

Use these examples as known illustrative mathematical constructions, not new scientific discoveries or tests of a model's creativity. Choose only the operation needed by the problem.

## A counterexample that specifies the next operation

Given nonnegative x1,x2 and observation y=x1+x2, the states (2,0) and (0,2) give y=2 but different x1. The sum is identifiable; x1 is not. A more elaborate estimator cannot recover x1 exactly from this y over the declared class. A lawful new observation can break the fiber: suppose a calibrated experiment preserves the same initial state across observations and applies the known map (x1,x2) -> (x1,2*x2). Observe z=x1+2*x2. Then x2=z-y and x1=2*y-z. This is an exact conditional inverse, not an assertion that a physical apparatus can implement the map. With additive errors e_y,e_z bounded by delta_y,delta_z, absolute x1 error is at most 2*delta_y+delta_z; the original nonnegativity and physically feasible preparation still matter. If z came from an unrelated initial state or the factor 2 were unknown, this construction would not justify the same conclusion. The obstacle locates the missing relation; a new primitive, measurement or intervention must supply it.

## One abstraction, distinct consequences

For a connected undirected graph with positive edge weights w_ij, let L be its weighted Laplacian and E(x)=x^T L x=sum over unordered edges w_ij*(x_i-x_j)^2. The single quadratic form gives two different results: its kernel is exactly the constant vectors (connectedness and positive weights imply every edge difference vanishes), and for the dynamics dx/dt=-Lx the mean is conserved while dE/dt=-2*||Lx||^2. This links equilibrium structure and a Lyapunov quantity. Conservation alone does not prove a convergence rate; a spectral-gap bound on the mean-zero subspace adds that result. A directed nonsymmetric coupling is not automatically covered. When designing a generative lemma, name each conclusion, the exact implication from the common object and the assumptions special to that consequence. If a reduced object forgets physical constraints, demonstrate which witnesses lift before using it to construct a mechanism.

## Proof route instead of proof ritual

For a finite-dimensional symmetric matrix, positivity of every eigenvalue is sufficient and necessary for positive definiteness; positive diagonal entries are only necessary. A proposed proof based on diagonal entries fails for [[1,2],[2,1]], whose eigenvalues are 3 and -1. Preserve the counterexample; find a different route (principal minors, a valid quadratic-form estimate, or exact diagonalization), rather than repeatedly testing the same insufficient predicate. In a genuinely open problem, a stronger intermediate lemma may serve several routes. State which implications are needed and which are still open. Do not claim proof merely because a stronger lemma has been named.

## When to change the question or mechanism

Identify the precise obstructed target. Separate an unachievable claim under fixed assumptions, a practically unavailable observation, and an unsolved proof. Ask whether a weaker but useful query, added lawful operation, alternate representation, or new theorem can survive. For comparisons of interventions retain common underlying worlds and policy-specific histories; matching marginal outputs alone need not preserve counterfactual relations. Prefer a constructive witness or discriminating consequence when one is available. Preserve an important theoretical branch even if experimental access is currently missing. Record the old proposition and changed assumption explicitly; the new construction is not proof of the old one.
