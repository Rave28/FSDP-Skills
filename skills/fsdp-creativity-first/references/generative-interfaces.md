# Generative interfaces: invent the missing relation between capabilities

Use this optional operation when two existing constructions, mechanisms or scientific objects could together enable a useful new consequence, but their shared variables or operating assumptions may conflict. Do not require a failed first attempt or force composition into an adequate direct solution. The mathematical operations below are standard relational reasoning used as an invention aid, not a newly established general method or measured creativity advantage.

## 1. Preserve a relation that supports construction

Fix the original target and the admissible component mechanisms. At a fixed external condition w, let component A admit internal witnesses u and boundary states p; let component B admit internal witnesses v and boundary states q. Project their respective feasible sets onto the **joint** boundary:

    P(w) = {p : exists admissible u satisfying A(u,p,w)}
    Q(w) = {q : exists admissible v satisfying B(v,q,w)}.

Keep the shared variables, units, timing, identities, resources and causal conditions on which the projection depends. If all intercomponent constraints are represented by p=q and the common condition w, and no omitted coupling relates u and v, exact identity-interface feasibility is equivalent to P(w) intersect Q(w) being nonempty. Necessity follows by projecting a joint witness. For sufficiency choose a common boundary and one admissible internal witness on each side; all remaining constraints hold by the declared separation. Retain or reconstruct those witnesses when delivering an actual construction.

More generally let an allowed adapter a have relation J_a(w) between p and q. The same proof gives feasibility exactly when there exist p in P(w), q in Q(w) with (p,q) in J_a(w), provided all adapter realizability and cross-component constraints are represented. The relation is a reusable object: it supports compatibility, reverse construction of an adapter, and an obstruction or lower bound over a declared adapter class. It need not retain irrelevant private state. If future objectives depend on private state, resource consumption, action histories or measurement errors, extend the boundary or retain the necessary feasible relations. An outer approximation can give a valid negative feasibility result when even its relaxed join is empty, but a nonempty outer join is not an existence certificate. An inner witness can establish existence but not exhaustion of all alternatives.

**Invention move:** instead of optimizing each component separately or accepting a failed join, ask which allowed change of interface preserves both mechanisms' hard requirements and creates a feasible joint witness. A new coupling law, time alignment, intermediary representation or preparation step may be the relevant invention. Prove its required property and check its allowed realization; do not silently relax the original contract.

## 2. Worked exact construction: a rate-preserving phase adapter

This is an abstract deterministic finite interface, not a physical device claim. Rate r is either 1 or 2 in a common unit; phase p is in Z/4Z. At each realized rate, the producer emits exactly the boundary listed by P; the consumer accepts exactly the corresponding boundary in Q. Both use the same actual rate. No other coupling or internal feasibility condition is assumed in this example. For the first design, the allowed adapter is a single constant phase rotation k in Z/4Z, applied to every boundary: (r,p) maps to (r,p+k mod 4). Rate must be preserved. The adapter is chosen before the rate is realized.

    P = {(1,0),(2,2)}
    Q = {(1,2),(2,0)}.

The separate rate and phase projections of P and Q are identical, but P and Q have empty intersection. Identity coupling is impossible even for a single realized rate. Both mechanisms are individually feasible. Their independent coordinate marginals lose the decisive relation between rate and phase.

For r=1 the required rotation is 2-0 = 2 mod 4; for r=2 it is 0-2 = 2 mod 4. Thus k=2 is the unique feasible constant adapter, satisfying both realized rates without observing which is present. With displacement defined as min(k,4-k), the exact minimum over feasible constant adapters is 2 phase units. This is a mathematical displacement criterion, not financial ranking. The witness is the mapped pair for each rate; no shorter allowed constant rotation works. A richer adapter grammar may change that optimum and requires a different claim.

## 3. A second consequence: determine whether feedback is necessary

Now keep the same allowed rotation family and change only the boundary relations:

    P2 = {(1,0),(2,1)}
    Q2 = {(1,1),(2,0)}.

The required rotations are k=1 for rate 1 and k=3 for rate 2. Each rate separately has a feasible adapter, but no single constant rotation works for both. The two quantified statements are different:

    for every rate r, there exists k satisfying the interface;
    there exists one k satisfying the interface for every rate r.

If the actual rate is reliably observed before selecting a rotation, an observation-conditioned policy k(1)=1, k(2)=3 guarantees the connection. If the information available to the adapter is the same at the two rates, no deterministic observation-conditioned policy can achieve this guarantee. A permissible random choice cannot give a pathwise guarantee in both rates either. Physical feasibility, observation delay and error are not solved by the algebra; if observations are ambiguous, require a common action in each compatible information class.

For arbitrary deterministic boundary maps p_A(r), p_B(r) in Z/4Z, the required phase difference d(r)=p_B(r)-p_A(r) mod 4 is a compact generative object for **this** rotation-only model. A fixed adapter exists exactly when d is constant. A deterministic observation-conditioned adapter exists exactly when d is constant on each observation fiber; then k is the induced function of the observation. Proof: in each rate the unique admissible rotation is d(r), so a single action per information fiber must match all its members. Conversely the fiber-constant value constructs a policy. This preserves compatibility and adapter construction, but does not retain the actual original phases, their separate physical meaning, or other downstream observables. Changing the permitted adapter family invalidates the uniqueness argument.

## 4. Selective composition and transfer

- Use the interface relation to generate distinct consequences only when it actually unlocks them. A common abstraction may support existence, optimization and counterexamples, but each needs its own original-system bridge. The `certified-generative-observer` Skill handles that larger construction when warranted.
- If every lawful adapter in the original class preserves a property violated by the target, investigate an expressivity obstruction; use `representation-escape` for a genuinely new permitted primitive, rather than renaming an impossible coupling.
- For physical cross-system transfer, establish what the boundary variables mean and whether the target realizes the source operation; use `mechanism-bridge-validator` when that bridge is unresolved. A phase rotation in a finite toy relation does not itself construct a real rate-preserving instrument.
- If the components share resources or private state not accounted for by the boundary, include those joint constraints; use `collective-constraint-feasibility` when needed. If actions must depend on observations, use `robust-intervention-designer` for the actual admissible policy class. Do not convert static existential feasibility into a real-time guarantee.

Optional transferable cue: when useful mechanisms fail to combine or can only be combined under separate witness choices, represent the exact joint interface, identify a lawful compatibility-changing operation, and derive a joint witness plus the failure boundary. This is the changed operation to reuse, not the example's particular phase values. An ordinary direct solution may accomplish the same work. Do not infer a causal benefit from these mathematical examples or inject the cue into protected experimental arms.
