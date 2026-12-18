# Optional semantic composition contract

Apply only when a handoff changes a consequential inference. This is a compact adaptation of the V7 consumer-aware interoperability contract and V7.1 paired-policy refinement (2026-11-24). It is not a runtime protocol, required object schema, new authority layer or validated routing algorithm.

## What a consumer needs

A producer supplies the actual property P under assumptions A_p, source and version, domain, evidence status and relevant mapping. A consumer under A_c requires property Q. Establish a valid domain map and A_c implies A_p, then P implies Q in the receiving problem, or provide another explicit sound bridge. Preserve units, variable identities, quantifiers, joint constraints, observation timing and representation loss. If this cannot be established, use the narrower conditional claim, develop a new sufficient premise, or do not import it. A source report, conjecture, proof, checked example and field observation are not interchangeable. An artifact with valid semantics is not authority to act.

## Exact, inner, outer and unknown sets

For the declared admissible set W, exact S=W, inner S subset W, outer W subset S; unknown if neither relation is justified. Require the same universe or an explicit transport. Inclusion is not evidence of empirical accuracy or a probability distribution.

- For a fixed feasible policy, a universal property proved on an outer set holds on W; an outer violating point may be spurious. A valid inner witness can refute it, but inner success is insufficient for robustness.
- A target reached by an admissible inner witness establishes existence. Excluding the target on a sound outer reachability set establishes nonreachability under that model. A failed inner search does not.
- For one common policy class P and a common information contract, a feasible policy on an outer family is feasible on W. Proving every policy fails on an inner family proves no policy succeeds on W. A single bad policy is not an impossibility proof.
- Re-derive inclusion when transforming objects. Projection preserves inclusion but may erase joint structure. Complement in the same universe reverses inclusion. Joining independently plausible witnesses does not create joint feasibility. Exact marginals do not make their product exact unless the required joint factorization is established. Probability and expected loss need a justified probability model.

Example: W={(0,1),(1,0)}. Each marginal is {0,1}, but the Cartesian product also contains (0,0),(1,1). The product is outer. The spurious (1,1) does not refute x+y=1 on W. A consumer requiring an actual counterexample must recover a valid joint world, not just two independently possible values.

## Actor information and intervention

An observer's inferred state and an actor's available observation are different. Keep a common nonanticipative policy pi, with identical decisions on indistinguishable histories; do not replace exists pi for every world by for every world exists action. Intersect safe feasible actions across compatible worlds for a one-step decision. For multistep decisions retain filtration, dynamics, allowed actions and jointly feasible disturbances. When actions affect observations or states, use the intervention-specific admissible history set W(pi), not a passive or other-policy set. For any valid inner/outer sets for that policy, worst loss over inner <= worst loss over W(pi) <= worst loss over outer (nonempty sets and a defined loss; use suprema if extrema are not attained). Bounds on the optimal worst loss require a lower bound across the whole admissible policy class and an upper bound from an actually feasible candidate; checking only selected policies is not a global lower bound.

Example: x in {-2,2}, d in [-1,1], u in [-2,2], x_next=x+u+d, loss |x_next|. When y=|x|=2, one common u is required. Worst loss equals max(|-2+u|,|2+u|)+1=3+|u|, minimized by u=0 with value 3. Observing sign(x) permits u=-x and worst loss 1. The target radius 1 is therefore unattainable with the original observation but attainable after adding the exact sign. A noisy sign leaving both states possible does not restore this worst-case guarantee. This is a conditional information-to-intervention construction, not proof of field sensor performance.

## Paired policy comparisons

Keep common admissible exogenous worlds w and policy-specific endogenous histories H(pi,w). Same random seed does not by itself justify a common-world mapping. Define D(a,b,w)=L(a,H(a,w))-L(b,H(b,w)). For minimization, a weakly dominates b pointwise only if D<=0 for all admissible w. A positive valid witness refutes that property. Strictness or expected gain requires its own definition; a hindsight policy with access to w need not be implementable. Regret against a specified competitor is the supremum of the paired difference, not a difference between independently selected extrema. For regret against a class, state that comparator class and compute the within-world best permitted comparator, with its information restrictions.

Example: a has marginal losses {0,2}, b has {1,3}. If paired worlds have (0,1),(2,3), a dominates and max difference is -1 (positive-part regret 0). If they have (0,3),(2,1), a fails dominance and max difference is 1. The marginal sets and individual worst losses are identical across these two joint models. From marginal outer sets A,B, the product A x B is a valid outer set for the joint outcome pair if both inclusions hold on the same comparison domain. A conservative sufficient dominance condition is sup A <= inf B; failure of this condition is not a counterexample. Justified paired structure may give a stronger result.

## Selective handoff examples

| Producer operation | Consumer operation | Required bridge |
| --- | --- | --- |
| Target inference / reverse scenario | Robust intervention | joint admissible worlds and trajectories, information, action class, coverage |
| Certified abstraction or representation | Proof / engineering application | preserved property, loss, lift or original-system witness |
| Mechanism bridge | Research-to-application compiler | source property actually realized in target conditions, interface and feedback |
| Adaptive semantic encoding | Semantic learnability | receiver-visible query, message, side information, permitted grounding; decoder existence distinct from actual learning |
| Collective feasibility | FET specialist | one jointly legal assignment, resource identities, same policy; native evidence separate |
| Historical evidence | Decision / model | source version, availability/effective time, decision information, no hindsight |
| Feedback | Method development | attributable observation, changed operation, consequence, trigger and failure boundary |

Use the corresponding specialist if its independent operation is genuinely needed; direct reasoning is equally valid. No obligatory invocation chain. Keep complementary alternatives with different capabilities. If a cyclic dependency cannot be resolved without new information, do not repeatedly bounce it across Skills. A coherent conditional result with explicit missing premise is preferable to invented closure.
