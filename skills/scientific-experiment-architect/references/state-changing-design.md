# Experiments that change the state they observe

## Construct a discriminating experiment from a hidden mechanism

Let a world w encode an immutable scientific target T(w), persistent parameters, initial preparation and relevant nuisance choices. Represent the current latent state s separately from w, retaining the memory needed for legal transitions and correlated disturbances. A permitted action a produces an observation o and a successor state s' according to a declared relation R(s,a). Observations are available only after the action's stated duration. The target is the initial/world property, not a value made equal in all worlds by destroying the sample. For a post-intervention target, define a separate appropriate model; do not relabel initial truth.

At an actual history, let B be the nonempty set of compatible current states. An action must be feasible in every s in B, and the set of possible observations is the union of the outcomes of those states. After receiving o, update by

    B_o = { s' : exists s in B with (o,s') in R(s,a) }.

Check the whole transition relation, including omitted measurements, failure outcomes, intermediate safety and resource feasibility. If an action is not legal in any one compatible state, it is unavailable to the operator until more is learned or the physical setup changes. A possible result with no matching state is an out-of-model event, not a certificate of the target. Stop with a determinate target only when every s in B belongs to a world with the same T. In a scientific protocol reserve out-of-model/inconclusive outcomes; a finite guarantee is conditional on the model containing all relevant possibilities.

## Exact finite horizon

For a finite model, positive integer durations d(a), and remaining time t, define V(B,t)=0 if the target is common. Otherwise

    V(B,t) = min over common legal a with d(a)<=t of
             d(a) + max over possible o of V(B_o,t-d(a)).

Use infinity for an empty choice or a branch that cannot resolve the target by the deadline. The minimum is finite precisely when such an adaptive experiment exists. A minimizer and its observation branches form a policy. Proof by induction in remaining time: every correct policy at a nonterminal history has a common legal first action; its continuation on each possible outcome must resolve that updated belief. Conversely, join the minimizer to valid child policies; positive durations ensure finite termination. This is a bounded finite decision-tree synthesis, not a statistical optimal-design theorem. Randomizing among actions cannot improve the guaranteed worst-case time if every randomization realization must be correct; a probability-risk objective is a different problem.

A fixed precommitted action sequence can still stop upon target identification. At one prefix keep the collection C of each unresolved observation-history belief, rather than unioning those beliefs and losing the observed history. Select a common legal action across their union. Replace each B in C by its possible nonterminal B_o; remove target-resolved branches, collapse only identical beliefs. The same remaining-time recurrence, with one shared action per prefix, gives the minimum worst-case duration of this fixed class. An adaptive policy can follow any valid fixed plan, so its optimum is never worse on the same declared model. A fixed plan requiring execution on already-resolved branches is a stricter class. The optional script solves the early-stopping class only.

## Three experimental moves

**Prepare before destructive readout.** Two mechanisms are observationally identical when a raw sample is probed; the probe consumes it. A preparation action changes both latent states, produces the same acknowledgment, and makes the later readout different for the two mechanisms. It provides no instantaneous discrimination but has enabling value. With one tick per action, prepare then probe gives two ticks; every one-action policy fails. Probe first destroys the relevant distinction in the reachable observational behavior (the immutable target remains different). The preparation action may be thermal, mechanical, computational or logical; validate its actual effect before importing this example.

**Adapt to a constraint rather than guess it.** Two target hypotheses and two routing conditions form four worlds. A one-tick routing check reveals L or R but not the hypothesis; a one-tick probe for the revealed condition then separates H0 and H1. The other probe is forbidden under that condition. An admissible universal assay of duration four exists at the initial state. The adaptive policy costs two ticks; no common one-tick action resolves all worlds, and every fixed prefix starting with routing leaves both L and R ambiguous and has no shared available probe. The fixed optimum is four ticks. The example is a finite hypothetical model; never interpret inferred routing as permission to use hardware.

**Design for failed observations.** An intended test can return an identical explicit "missing" outcome in both hypotheses and consume the specimen. A nominal success branch does not make the protocol guaranteed; the missing branch is unresolved. A costly independent backup or a preserved second sample may restore a finite policy, but only if included and feasible in that branch. If a failure outcome is probabilistic rather than adversarial, use a justified risk model. Do not claim impossibility in all experiment classes from a bounded deterministic/adversarial result.

## Avoid a deceptive abstraction

If two worlds can match every allowed history, there is no guaranteed terminal discrimination in that class. If a particular action erases the only useful latent difference, preserve that as a local obstruction, not a statement that no earlier preparation would have worked. If an informative preparation violates the target's regime, it changes the question. For example, a manipulation that creates a new physical mechanism cannot establish that the mechanism existed before intervention unless an explicit valid bridge is proved. Predeclare the scientific interpretation of each branch. Statistical design may support probabilistic discrimination even when exact outcome support overlaps; model discrepancy and out-of-class alternatives require additional treatment.
