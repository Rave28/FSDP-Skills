# Sharp bounds and causal witness construction

## Observational binary law

Write p_dy=P(D=d,Y=y). With only binary consistency Y=Y(D), no interference and unrestricted joint assignment/potential outcomes, missing Y(1) for untreated and Y(0) for treated can take either binary value. Thus

    -(p_01+p_10) <= ATE <= p_00+p_11.

For the lower endpoint set missing Y(1)=0 and missing Y(0)=1; reverse for the upper endpoint. The observed cell masses do not change. The witnesses are realizable by assigning a latent type (D,Y(0),Y(1)) with those masses. Every intermediate value follows by mixing endpoint worlds. This is the binary consistency-only bound, not a confidence interval or adjusted effect. The observational association P(Y=1|D=1)-P(Y=1|D=0) may be undefined if an arm has zero mass.

## Independent binary instrument as a transport problem

Let Z be binary assignment, D received binary intervention and Y binary outcome. Assume Z is independent of the full response type, both Z arms have positive assignment probability, the same target population is represented by their exact conditional tables, no interference, consistency D=D(Z), and exclusion Y=Y(D). Define type t=(d0,d1,y0,y1), with D(z)=dz and Y(d)=yd. There are 16 possible types, or 12 under monotonicity d0<=d1. Arbitrary dependence of the four bits is allowed. Let w_t>=0 be their masses summing to 1. The observed four-cell arm table for each z imposes:

    sum_{t:(D(z),Y(D(z)))=(d,y)} w_t = p_z(d,y).

For every feasible set of weights, choose a latent type at random with those weights and an independent Z. Its deterministic response functions reproduce both exact arms. Conversely every model in this response-type class yields weights satisfying these constraints. Thus the constraints characterize the exact compatible laws, not just necessary moment bounds.

A useful constructive simplification: represent each type as a directed edge joining its cell in arm 0 to its cell in arm 1. Supply is arm-0 mass, demand is arm-1 mass. Distinct types can have the same endpoints; retain parallel edges rather than collapsing the unobserved potential outcome. This forms a small capacitated transport problem with source and sink. Each edge carries a mass w_t and an objective cost, e.g. y1-y0 for ATE, 1[y1>y0] for benefit, 1[y1<y0] for harm, 1[d1>d0] for complier mass, or 1[d1<d0] for defier mass. Minimize the linear sum, then minimize its negative. Endpoint worlds and all mixtures are valid population models; the range is sharp. Different objective endpoints need not hold simultaneously. To bound a joint target, optimize its actual joint function over shared weights.

### Certificates

For a feasible complete flow, all source and sink capacities are filled; type-edge flow sums to one. A residual arc permits increasing a flow within capacity or reversing existing positive flow with negated cost. If there are potentials pi on nodes such that every available residual arc (u,v) of cost k satisfies k+pi[u]-pi[v]>=0, every residual cycle has nonnegative cost by telescoping. The difference between any other feasible complete flow and this one decomposes into such cycles, so no other feasible flow has lower cost. For an upper bound use the negative objective. This provides a checkable optimality witness independent of the search history. Successive shortest residual path augmentations start from the acyclic zero-flow graph and preserve min-cost optimality for the shipped amount; the final potential check is also performed. A resource cap returns unresolved rather than a bound.

If maximum flow cannot ship one, the reachable left cells L from the source and reachable right cells R provide a cut. Before completion, no type edge of capacity 1 can be saturated, since total shipped mass is less than 1. Every allowed type leaving L therefore ends in R. Supply in L exceeds total demand in R. No coupling can satisfy both tables, so the declared IV model is inconsistent. This is not proof which premise is wrong. Exact population tables may violate the model; empirical estimates may violate inequalities through sampling variability. Do not label noisy sample proportions a structural contradiction without inference.

### Independent finite verification scope

For tables with integer masses after scaling by N, flow constraints have an integral optimum (standard network-flow integrality). One can verify small models by enumerating all integer compositions of N across the type list and directly accumulating both arm tables and objective ranges. This is a separate reference algorithm. It verifies bounded instances; the transport equivalence and residual proof establish the general exact-model statement. The included Python helper uses rational capacities and integer costs; no statistical inference, no nonbinary/general DAG identification or estimated instrument validity.

## What an IV ratio does and does not identify

With the above premises, first stage Delta_D = E[D|Z=1]-E[D|Z=0] = P(C)-P(F), where C denotes compliers and F defiers. Assignment effect Delta_Y = P(C)E[Y(1)-Y(0)|C]-P(F)E[Y(1)-Y(0)|F]. Under monotonicity, no defiers; when P(C)>0, Wald ratio Delta_Y/Delta_D identifies the complier average treatment effect (LATE). Without monotonicity the ratio generally does not have this interpretation; with zero first stage it is undefined. Even with monotonicity, unknown effects in never/always-takers can reverse the sign of ATE. Benefit/harm proportions require joint potential outcomes and are not recovered simply from ATE. Positive ATE does not imply no harmed units. See the complementary-evidence construction for what extra outcome information can close the population contrast.
