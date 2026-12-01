# Mechanism transport patterns and worked illustrations

Use only patterns that help construct the requested target result. These are analytical illustrations, not empirical or Skill-performance results.

## 1. Choose the direction that serves the target

Let S and T denote admissible source and target objects. For a universal target claim, a sufficient route is a map r:T->S such that source assumptions hold for r(t) for every relevant t, and the source conclusion P(r(t)) implies Q(t). For an existence claim, a map l:S->T carrying a particular source witness to an admissible target witness suffices if it also transports the desired property. A bijection is unnecessary when the goal only needs one direction. Show what the map forgets and whether the target property is invariant over each fiber of r.

For a source update F and target update G with r(G(t))=F(r(t)), the relation holds along target trajectories within its domain if transitions remain admissible there. If actions matter, include action transport and information histories: r(G(t,u))=F(r(t),a(t,u)) is only helpful for an implementable source/target policy when the action map can be realized from permitted observations. A commuting equation on a subset of trajectories is not exhaustive target coverage. For stochastic dynamics, use the appropriate transition-law or coupling correspondence rather than replacing it with deterministic equality.

Constructive maneuvers: transport an invariant to constrain a target, transport an obstruction to reveal a missing primitive, preserve a bottleneck while changing the implementation, replace a failed assumption with a new interface, or preserve only the target-relevant quantity. Do not conflate these moves.

## 2. Approximate transport can still yield a useful guarantee

Suppose source dynamics F have a fixed point z* and satisfy ||F(z)-F(z*)|| <= rho ||z-z*|| on the relevant domain, with 0 <= rho < 1. A target trajectory t_k has a mapped state z_k=r(t_k) and residual ||z_{k+1}-F(z_k)|| <= epsilon. Assume both inequalities hold at every relevant step. Then by the triangle inequality,

    e_{k+1} <= rho e_k + epsilon, where e_k=||z_k-z*||,
    e_k <= rho^k e_0 + epsilon(1-rho^k)/(1-rho).

This yields a target-relevant bound even without exact conjugacy. If the target observable h(t) satisfies |h(t)-h*| <= K ||r(t)-z*||, multiply the bound by K. Without such a lift, only the mapped state is controlled. A noninjective r can hide divergent target states; do not claim full target convergence. The residual, domain invariance, scale and output inequality are new target obligations, not facts inherited from the source theorem.

## 3. Transport a conservation mechanism into a hydraulic network

A linear electrical resistor network has flows i_e=g_e(v_i-v_j), with positive conductance and balanced nodal injections. In a steady incompressible hydraulic network with positive *linear* resistance, map voltage difference to pressure difference, current to volumetric flow, and conductance to hydraulic conductance with appropriate units. Nodal conservation and linear pressure-flow relations then have the same algebraic form. The electrical solution method can construct a hydraulic steady-flow candidate under these assumptions. Nonlinear turbulent losses, changing valves, pumps, storage and transients may break the assumed relations. Pressure positivity, device limits and boundary conditions remain target constraints. A useful repair is to use the linear relation locally with a justified residual or replace the source law by an appropriate monotone nonlinear relation. This is functional transport, not evidence that a specific physical network has been calibrated.

## 4. Intervention failure despite exact passive agreement

With binary latent Z, compare X=Z,Y=X with X=Z,Y=Z. Both passive supports are {(0,0),(1,1)}. The identity map matches the passive observables exactly. Setting X=0 changes the first mechanism's Y to 0, while in the second Y may remain 1. A mechanism bridge used to design a control must preserve the response to the intervention, not merely the passive support. A restricted bridge can still be useful for passive classification; it cannot guarantee control.

## 5. Carry a negative result into a construction

A capacity-allocation theorem may exclude a schedule when a subset of tasks has fewer admissible resource-time slots than its total demand. Translate tasks, units of demand, shared slots and feasible assignment constraints; a Hall-type deficiency can transfer if the target really reduces to the corresponding matching problem. If tasks need consecutive slots or simultaneous teacher/room assignment, the simple matching reduction may be only a necessary condition. Use the violated subset as a design signal: add an allowed slot, adjust an admissible resource, or discover a different feasible representation. Do not change a protected policy simply to create a witness.

For a handoff, give the target function, the relevant map, the preserved relation, changed conditions, a target witness or conditional consequence, and the lost distinction. A downstream consumer need not reconstruct the source investigation unless its validity depends on it.
