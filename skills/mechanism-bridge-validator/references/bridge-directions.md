# Bridge directions and illustrative constructions

Use these examples selectively. They are mathematical illustrations, not experimental evidence for Skill efficacy.

## Transfer certificate by claim type

Let S and T be the source and target admissible systems. Specify maps only on the objects and operations relevant to the result. In a deterministic transition model with source update F and target update G, a state map p:T->S and admissible action map q may satisfy p(G(t,a,d)) = F(p(t),q(a),r(d)). This equality, if established over every relevant feasible transition, supplies a simulation in the indicated direction. It need not be invertible; it need not lift arbitrary source trajectories; it need not preserve the objective, observation, or physical implementation. State additional bridges explicitly.

- Universal claim: a target-to-source map and a source property that implies the desired target property may suffice. A many-to-one abstraction can erase the very property of interest.
- Existence: give a concrete feasible target lift; an abstract or source witness is insufficient by itself.
- Path: require one consistent target realization of all steps. Independently realizable adjacent transitions need not compose.
- Optimization: compare like feasible classes and map objective values/bounds in the right direction. A source optimum does not establish target optimality merely because one solution maps.
- Intervention: compare admissible action-modified mechanisms, actor information and regimes, not only passive distributions or trajectories. State whether the bridge transfers a structural implication, observed association, or interventional consequence.

## Worked transfer: conserved flow to resource assignment

For a simple one-period assignment with jobs A,B, each requiring one unit, and resources R1,R2 each with capacity one, construct a bipartite flow network: source->jobs arcs capacity one; allowed job->resource arcs capacity one; resource->sink arcs capacity one. An integral flow of value two yields a simultaneous assignment and an assignment yields such a flow. Both directions preserve the defined capacity constraints. If both jobs are permitted only R1, each job is individually feasible but the maximum flow is at most one; there is no joint assignment. A multi-period timetable with setup, non-overlap, travel or continuity constraints is not automatically represented by this network. Add those constraints and re-establish the bridge, or restrict the conclusion to the one-period model. This is an established mathematical adaptation, not a novelty claim.

## Break case: observational versus interventional transfer

Let Z be binary. In system A, X=Z, Y=X; in system B, X=Z, Y=Z. Both give observed pairs (0,0),(1,1). Under do(X=0), A gives Y=0, whereas B gives Y=Z. Equality of passive pairs does not transport an intervention guarantee. A useful narrower transfer is equality of the passive relationship; a control claim requires a new mechanism-level condition.

## Handoff only when needed

Name the source and target versions, map, preserved relation, changed premise, target-side witness/derivation and coverage. If a represented set approximates an actual set, state exact/inner/outer/unknown and direction. For a downstream policy comparison preserve the justified common-world relation; do not pretend arbitrary matched labels or common random seeds establish causal correspondence. No shared runtime or automatic Skill dependency is assumed.
