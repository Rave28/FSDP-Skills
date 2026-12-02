# Constructive conservative and dissipative exchange

## Closed linear stock network

Let x_i>=0 be stocks, C_i>0 capacities, p_i=x_i/C_i potentials. Each undirected edge has g_ij>=0, with declared orientation i->j. Intended dynamics: dx_i/dt=-sum_j g_ij(p_i-p_j). For one shared integrated amount Q_ij, debit i and credit j, so sum_i x_i is invariant. Any connected component of positive conductance separately conserves its stock. With E=1/2 sum_i x_i^2/C_i, dE/dt=-sum_edges g_ij(p_i-p_j)^2<=0. This is a convex storage/Lyapunov function; call it physical energy only if dimensions and constitutive meaning justify that. In the closed model, steady potentials agree on each connected component; mean potential is total component stock divided by total capacity. No external sources, sinks, upper stock constraints, reactions, nonlinear transport or actual FMUs are included in the helper.

### Explicit and implicit steps

Explicit uses Q=h*g_ij*(p_i-p_j) from a common snapshot. Mass is conserved for all h, but uniform positivity for every nonnegative x holds iff h*sum_j g_ij<=C_i for each node. In stock coordinates the off-diagonals are nonnegative, and the diagonal coefficient is 1-h*sum_j g_ij/C_i; a negative diagonal gives a unit-stock basis counterexample. Violating this condition does not mean every initial state becomes negative.

Backward Euler solves (C+hL)p'=x, with C diagonal capacities and L graph Laplacian. It is uniquely solvable since C+hL is SPD: v^T(C+hL)v=sum C_i*v_i^2+h*sum g_ij(v_i-v_j)^2>0 for v nonzero. Positivity: if a minimum p'_i is negative, the ith equation has C_i*p'_i+h*sum g_ij(p'_i-p'_j)<0, contradicting x_i>=0. Sum equations gives exact mass balance. Dot the step equation with p' and use the quadratic identity to obtain

    E(x')-E(x) = -h sum_edges g_ij(p'_i-p'_j)^2 - 1/2 sum_i (x'_i-x_i)^2/C_i.

The final term is numerical dissipation, not an independently measured physical sink. This is unconditional one-step positivity and dissipativity for the stated closed model, not unconditional accuracy or all-purpose stiff-system stability.

### Why exact local integration is not sufficient

Two reservoirs with C1=1,C2=2,g=1 and x=(1,0). If each independently integrates its local ODE exactly over h=2 ln 2 while holding the other potential at the old value, p1'=1/4 and p2'=1/2, so x'=(1/4,1) and total stock is 5/4 instead of 1. The exact intended joint potential difference decays by exp(-h*g*(1/C1+1/C2))=1/8, yielding shared Q=(1-1/8)/(1+1/2)=7/12 and x'=(5/12,7/12). Both independent solvers are locally exact; the invented stock comes from a wrong interface law, not an integration error within each component. A global residual may hide opposite edge residuals elsewhere.

## Two-node safe interface and reconciliation

For a pair with d=p_i-p_j and s=1/C_i+1/C_j, a common Q gives new difference d'=d-sQ and

    Delta E = -d Q + s Q^2/2.

For downhill transfer without crossing equilibrium, choose Q in the closed interval between 0 and d/s (orientation can be negative). This interval is exactly the no-reversal/no-overshoot downhill constraint, and preserves nonnegative stocks and E nonincrease. At d=0 it is {0}. It is stricter than energy nonincrease alone: the latter allows overshoot up to twice the equilibrium transfer. The pair backward Euler choice Q=h*g*d/(1+h*g*s) lies in the interval. Its difference factor 1/(1+h*g*s) is an approximation to the exact exp(-h*g*s); the latter is not implemented as a rational function.

If independent simulators propose amounts Q1 and Q2 in the SAME oriented units and interval before commit, choose the common Q minimizing w1(Q-Q1)^2+w2(Q-Q2)^2 for positive declared weights, subject to the interval above. Strict convexity gives a unique solution: clip the weighted mean to the interval. Uncoordinated commit changes total stock by Q2-Q1. This projection prevents that error and preserves the chosen properties; it is not a theorem that the projected amount matches the physical flux. Weights and the no-overshoot premise need justification. If simulators cannot accept the common transfer, jointly solve or replay with supported state restore; do not overwrite actual black-box state or repair its history silently. If simultaneous constraints include upper bounds or mandatory flows, intersect the actual feasible sets and report emptiness; the helper covers only the stated pair model.

## Pair composition and shared-resource contention

Sequentially apply each pair backward-Euler exchange from the CURRENT state. Each substep preserves mass, positivity and E nonincrease, so their composition does too for any positive h. For a fixed finite edge list the scheme is first-order consistent as h tends to zero (each edge map I+h*F_e+O(h^2), composition adds generators); it is not the same map as joint backward Euler or exact flow. Reversing the order generally changes the result. For unit capacities and conductances on chain A-B-C, x=(1,0,0), k=h/(1+2h), forward edge order gives (1-k,k(1-k),k^2); reverse gives (1-k,k,0). Difference (0,-k^2,k^2) is entirely due to ordering. For small h the exact continuous x_C(h) has leading h^2/2; forward/backward orders have different leading coefficients, despite both passing conservation. Averaging them does not by itself make a second-order method: pair backward Euler is first-order. Use an actual symmetric second-order or exact-edge scheme and prove its appropriate order if required.

A parallel application of individually safe pair transfers computed from the same snapshot can fail. Unit-capacity star with center stock 1, three empty leaves, g=1,h=10: each independent pair proposes 10/21, a safe amount below 1/2. Their sum is 10/7, so the center becomes -3/7. Pairwise feasibility does not imply joint feasibility.

### Maximal common transfer scale (constructive repair)

Keep one oriented transfer proposal q_e per edge. Form net change d = Bq where incidence B has -1 at sender and +1 at receiver. Consider x(theta)=x+theta*d, 0<=theta<=1. Mass conservation holds automatically. Define

    A=sum_i p_i*d_i,   B2=sum_i d_i^2/C_i.
    Delta E(theta)=theta*A + theta^2*B2/2.

For downhill snapshot proposals A=-sum_e q_e*(p_sender-p_receiver)<=0. If B2=0 then d=0 and use theta=1. Otherwise positivity and energy nonincrease are both satisfied for exactly the interval from 0 to

    theta_max = min(1, min_{i:d_i<0} x_i/(-d_i), -2A/B2).

An empty inner minimum is +infinity. The formula follows by solving the linear nonnegativity inequalities and the scalar quadratic inequality for positive theta; zero is always feasible. It is the largest common scaling along THIS fixed proposal ray, not the optimal choice over independent edge flows, and it does not impose no-gradient-reversal on every edge after simultaneous commit. In the star above theta=7/10, so all three committed flows are 1/3 and x'=(0,1/3,1/3,1/3), E decreases by 1/3. An energy limiter can also bind even when no stock is close to zero (five leaves initially 9, center 10, otherwise same unit model: theta=7/10, E unchanged). Require strict dissipation or other physical constraints separately if needed. Large-step limiting can seriously alter response and equilibrium approach; the identity map is safe but inaccurate. For the particular downhill pair-BE proposals, at fixed admissible state the limiter is inactive for sufficiently small h unless d=0 (then it is trivially inactive): losses only from positive stock, and A is order h negative whenever any active potential difference exists, while B2 is order h^2. Thus first-order consistency is retained locally; no global convergence-rate or field claim follows merely from this argument.

The optional helper implements this scale for the linear closed network, with exact rational arithmetic and explicit proposal and accepted-transfer ledgers. More complex capacity, multiple conserved species, stiff dynamics and nonconvex storage require a different jointly feasible construction. Preserve the physical transaction owner and commit boundary.
