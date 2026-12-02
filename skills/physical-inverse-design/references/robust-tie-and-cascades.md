# Robust passive link sizing and scoped cascade reasoning (Stage 037)

## Applicability

Use for a small abstract linear passive network, e.g. steady thermal conduction with ideal isothermal nodes and specified balanced heat injections. Fixed branch flux capacities are separate limits, not conductance. The all-low base graph must connect every node in each supplied scenario before adding the tie. There are no dynamic temperature, storage, nonlinear transport, switching, reconnection, protection-delay, real-grid or field-safety claims. Do not use for a real asset targeting/failure optimization. An actual safety decision requires domain-native modeling and qualified evidence. All examples are artificial normalized systems.

## Exact sizing under a single scenario

Anchor one node and let A be the positive definite reduced Laplacian, p the balanced injections with the anchor coordinate removed, and b the reduced incidence of a new link. Set x=A^-1 p, z=A^-1 b, R=b^T z>0, d=b^T x. A new conductance g>=0 gives

    x(g)=x-z*d*t,  t=g/(1+g*R).

Verify by multiplying by A+g*b*b^T. The new flux is d*t. Existing edge e with fixed conductance h_e has flux h_e*b_e^T x - h_e*d*b_e^T z*t. Signed temperature drops have the same affine form. Hence an inclusive interval l<=a+c*t<=h yields an interval in t (or a constant truth/failure if c=0). Intersect with the allowed finite design range mapped to t; invert g=t/(1-R*t). This is exact, not a derivative extrapolation. Intersect the resulting g intervals across all scenarios; never share t across scenarios with differing R. Return a design witness and binding constraints, or a scoped empty interval. A disconnected base is unsupported here, not a proof of physical infeasibility.

A tie with d=0 causes no change to any potentials or fluxes in this scenario, regardless of its conductance. This is a useful nominal-invisibility design condition. It need not remain true under asymmetric perturbations. Distinguish aggregate effective resistance (nonincreasing for an added positive link at fixed current) from individual branch load, which can increase or decrease.

## Exact continuous-box verification

Assume fixed p and a nonempty product of nonnegative conductance intervals, with all-low connected. Include every original edge flux, the tie flux, and desired signed drops in the observable vector Y. Hold all conductances except one fixed; varying that conductance from its lower bound changes the reduced Laplacian by a rank-one update. All drops and other-edge fluxes are affine in a common monotone t. The varying edge's own flux is also affine: with initial h and potential drop d, its new flux is (h+g)*d/(1+gR)=h*d+d*(1-hR)*t. Thus the complete Y lies on the segment between its values at the endpoints of the coordinate. Repeatedly applying this observation proves Y(box) is contained in the convex hull of the full box's corner Y values.

An equivalent joint-weight formula: det A(g) is multi-affine (each parameter changes A by rank one). For each observable, det A(g)*Y(g) is also separately affine, by the same rank-one identity, including the varying edge's own flux. With standard multilinear interpolation weights lambda_v(g) on the box corners v, 

    Y(g)=sum_v omega_v(g) Y(v),
    omega_v=lambda_v(g)*det A(v)/det A(g),
    omega_v>=0, sum_v omega_v=1.

Therefore every linear observable bound holds everywhere iff it holds at every corner. Likewise the maximum of any fixed convex function of the joint observable vector is attained at a corner. This is a containment, not equality of the physically attainable set with the convex hull. In particular, do not claim all combinations of marginal extrema are attainable. Both lower and upper bounds on linear observables are covered; a lower bound on a general convex function is not covered. Checking only all-low/all-high suffices for monotone aggregate conductance in an appropriate boundary model, not for branch fluxes. With an outer box for correlated uncertainties, a pass is a conservative guarantee in the declared model; a failed box does not prove failure on the smaller true set.

For one adjustable tie g and independent nuisance intervals, apply the corner theorem for each fixed g, then intersect the single-scenario g intervals for every nuisance corner. This is a sharp feasible interval over the full declared boxes. If capacity or injection changes with the uncertain conductance, if the all-low graph is disconnected, if one chooses multiple links simultaneously, or if the underlying physics changes, rederive the bridge. Separate individual feasibility is not compositional. Enumeration is exponential in the number of genuinely uncertain coordinates; use a justified larger method for large networks. A proof of static no-overload for all supplied scenarios is not proof of dynamic safety or an unmodeled cascade law.

## Worked normalized thermal example

S-A-T and S-B-T have unit conductances nominally. Inject 1 at S and withdraw 1 at T. The S-A and S-B edges have capacities 1; A-T and B-T have capacities 3/4. The new A-B tie has capacity 2/5 and design range [0,4]. Bound S-T drop by 7/4. In two explicitly declared disturbed scenarios one of the input branches is absent; A-T and B-T have independent conductances a,d in [1,6/5]. Nominal tie flux is zero. In either disturbed scenario with direct output conductance d and alternate path conductance a, the equivalent alternate conductance is h=ga/(g+a). Direct and alternate fluxes are d/(d+h) and h/(d+h), respectively. The tie carries the alternate flux in absolute value. For direct flow <=3/4, h>=d/3, worst at (a,d)=(1,6/5), gives g>=2/3. Tie flow <=2/5 means h<=2d/3, worst at (a,d)=(6/5,1), gives g<=3/2. Other branch bounds and temperature drop hold throughout that interval. Thus the exact feasible interval is [2/3,3/2]. If instead a=d=s in [1,6/5], these conditions reduce to g>=s/2 and g<=2s. The temperature bound holds for all s at g>=3/5, since total resistance decreases with s and with g. Thus the correlated interval is [3/5,2].

The one-link interval does not compose: in one fixed disturbed toy scenario a=d=1 with alternate branch capacity 2/5, one tie of conductance 2 produces alternate flow 2/5; two such parallel ties together produce 4/9. Recheck the full combined design.

## Independent parallel paths: a different exact result

Assume positive conductances g_i, fixed capacities c_i>=0, imposed total load P>=0 and independent parallel paths sharing only ideal terminals. A path carries P*g_i/sum_{j in S}g_j. An overloaded path (strict > c_i) is removed irreversibly and the load is redistributed immediately over survivors. Ignore all other dynamics. Let r_i=c_i/g_i. A nonempty S is stable iff P<=min_{i in S}r_i*sum_{j in S}g_j. Any stable subset S is contained in every set reached by overload-only removal starting at the full bank: while it remains a subset, the denominator in the larger set is at least its own denominator, so none of its members is overloaded. The terminal set is stable or empty, hence equals the union of all stable nonempty subsets; all serial removal orders and synchronous removal yield it. This is the greatest surviving set under this exact model, not an optimal control action or a probabilistic guarantee.

For a candidate stable S let t=min_{i in S}r_i. Enlarging S to all i with r_i>=t preserves stability. Therefore the greatest feasible load supporting any nonempty stable subset equals max_{t in {r_i}} t*sum_{i:r_i>=t}g_i. The no-initial-overload threshold is min r_i*sum_i g_i, which can be strictly smaller. Boundary equality is safe by the declared strict-overload rule. For g=(1,2,1), c=(1/5,1,1), the thresholds are 4/5 and 3/2; at load 1 the ideal final surviving set is the last two branches. Do not intentionally exceed equipment ratings or infer real failure outcomes from this normalized example. General graph cascades do not inherit this monotone pruning argument. A protection policy may require no branch loss at all; then the stronger no-overload constraint controls.

## Helper and verification

Use `python -B scripts/robust_tie.py examples/robust_silent_tie.json` for the exact interval. Add `--evaluate 2/3` to rebuild the network at every corner and obtain exact flux/drop witnesses at a design point. See [robust-tie-contract.md](robust-tie-contract.md) for exact input and limits. Run `python -B -m unittest discover -s tests` for local regression checks. The optional `parallel_survival` function uses exact Fraction inputs and the specified simplified removal model. Use directly when the theorem suffices. Do not claim independent model performance or real-device validation from these checks.

## Source context and novelty boundary

- Witthaut and Timme, *Braess's paradox in oscillator networks, desynchronization and power outage* (2012), DOI 10.1088/1367-2630/14/8/083036. Abstract and article exposition inspected via web results; motivates nonmonotone local network performance; not our linear thermal theorem.
- *Understanding Braess' Paradox in power grids* (Nature Communications, 2022), DOI 10.1038/s41467-022-32917-6. HTML excerpts on physical evidence and local flow increases were inspected; the paper's experimental setup is distinct and not reproduced.
- *Vertex results for the robust analysis of uncertain biochemical systems*, https://pmc.ncbi.nlm.nih.gov/articles/PMC9485104/ . Theorem 1 and adjacent proof excerpts inspected: vertex properties for totally multi-affine uncertainty and tight sensitivity bounds. Our use is an explicit specialization to rank-one passive-network updates and simultaneous branch flux/drop design; no global novelty claim.
- Roy, Kundu, Manna, *Fiber bundle model with highly disordered breaking thresholds* (2015), DOI 10.1103/PhysRevE.91.032103. Abstract inspected, full text not accessed. Related equal-load-sharing collapse literature, not evidence of the weighted toy example or a new general cascade theorem.
