# Constructive transport bounds

## Passive linear network

Take an undirected graph with edge conductances g_e >= 0, two fixed terminal potentials p_s=1 and p_t=0, and all other nodes floating with no sources. The unit potential difference is a normalization; multiply conductance by the actual imposed difference for flux under the same linear law. Edge flux is g_e(p_u-p_v). This applies to ideal resistors and to steady linear conduction under isothermal-joint, no-loss assumptions. It is not a generic hydraulic/turbulent or transient model.

The effective conductance is

    G(g) = min_{p_s=1,p_t=0} E_g(p),
    E_g(p) = sum_e g_e (p_u-p_v)^2.

Stationarity at free nodes yields flux balance. At a minimizing field the energy equals source flux under unit difference, by discrete summation by parts. Components connected to neither terminal may take any constant potential, with no contribution. Disconnected terminals give G=0; no spurious regularizing conductance is needed. This variational principle yields reciprocity (replace p with 1-p), concavity in g (infimum of affine functions), and componentwise monotonicity. Thus for a nonnegative conductance box the exact lower/upper extrema occur at all-low/all-high. This statement is for the entire box, not a claim that individual edge uncertainties are probabilistically independent or that every physical combination is realizable. An outer box gives safe outer bounds if justified.

### Finite-change design leverage

For two conductance vectors g and h=g+d, both nonnegative, let p and q minimize their energies respectively. Then

    sum_e d_e (q_u-q_v)^2 <= G(h)-G(g) <= sum_e d_e (p_u-p_v)^2.

Proof: evaluate the new energy at the old minimizer for the upper bound, and the old energy at the new minimizer for the lower bound. Holds for mixed increases/decreases, disconnected cases and topology changes within the fixed candidate graph. For a smooth anchored positive-conductance model, this also gives the derivative dG/dg_e=(p_u-p_v)^2. If adding an edge joins two equipotential points in an old minimizing field, G cannot increase: monotonicity and the upper bound coincide. This is a constructive screening rule for useless material placement, not a proof that several coordinated changes are useless. A derivative at zero or an arbitrary floating-component field need not describe every one-sided change; use the two-sided inequalities rather than assume differentiability.

## Sharp nominal volume bound for rod networks

Suppose each candidate edge is a straight or modeled one-dimensional rod of length l_e>0, common positive conductivity kappa, freely chosen constant cross section A_e>=0, material volume v_e=l_e A_e, and conductance g_e=kappa v_e/l_e^2. Intersections and interfaces are idealized as zero-volume isothermal nodes; no other material or heat losses. Total volume <=V. Let D be shortest candidate s-t path length (weighted by l_e), before allocation. If no route exists, G=0 for all allocations.

For a connected candidate route use trial potential p_v=max(0,1-dist(s,v)/D), taking p_v=0 in disconnected components. It has the required terminals and |p_u-p_v|<=l_e/D on every edge. Therefore

    G <= sum_e g_e (l_e/D)^2 <= kappa V/D^2.

Attain the bound by putting all V on any shortest path, with constant area A=V/D along that path and zero volume elsewhere. Its series resistance is D^2/(kappa V), so G=kappa V/D^2 (if V=0, G=0). This is an exact global optimum in the stated freely allocated rod-graph class, not in a general continuum or constrained manufacturing class. Extra constraints, e.g. area limits, multiple sinks, material heterogeneity, robustness, convection or interfaces, can invalidate the attaining design; a broader relaxation may still be an upper bound if all real designs embed in it.

## Sharp robust allocation across independent parallel paths

Assume m independent one-dimensional parallel paths, disjoint internally and sharing only ideal terminal temperatures. Each path i has length L_i>0, uniform material conductivity k_i>0, constant cross section (or free sizing along a uniform path, for which constant area is optimal by Cauchy-Schwarz), allocated volume v_i>=0, conductance g_i=k_i v_i/L_i^2. Define a_i=L_i^2/k_i (volume per unit conductance), sort ascending. Assume any at most f entire paths may be disabled, no change to the others, no common terminal failure, no shared material segment. Budget sum a_i g_i<=V. A path outage removes its positive conductance from the parallel sum.

Worst remaining conductance is the sum of the smallest m-f conductances (including zeros). This objective is permutation invariant. If a_i<=a_j and g_i<g_j, swapping conductances cannot increase cost and preserves worst performance. Thus some optimum has g_1>=...>=g_m>=0 in ascending a order. Write z_k=g_k-g_{k+1}>=0, g_{m+1}=0, and A_k=sum_{i<=k} a_i. Then

    cost = sum_k A_k z_k,
    worst = sum_k max(k-f,0) z_k.

Therefore worst <= V max_{k>f}(k-f)/A_k. Equality by choosing a maximizing k, g_i=V/A_k for i<=k and zero otherwise. If f=m, worst is identically zero and no material is needed; if V=0, all zero. Tied maximizing prefixes can yield other optima by mixing increments; no uniqueness claim. The selected design equalizes *conductance*, not volume or cross section. The efficient number of active routes can exceed f+1. Without failures, the cheapest path is optimal (one maximizing prefix always exists). 

This is a constructive continuous inverse-design result with an explicit attainment witness. For a general network with shared internal segments, edge faults or changing boundary conditions, it is not a global optimality theorem; solve the actual network and its admissible scenarios. Common failures, path interaction, contact resistances, cross-section caps, minimum feature size, or extra constraints on volume can destroy the prefix construction. For a specified target G_req>0 and f<m, minimum volume in this ideal family is G_req / max efficiency. If additional uncertain conductivities can vary independently and have justified positive lower bounds, use those lower conductivities for a robust lower-performance design; upper-performance constraints require separate treatment.
