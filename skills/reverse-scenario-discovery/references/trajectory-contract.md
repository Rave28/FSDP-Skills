# Backward reachability with meaningful coverage

## One possible formulation

For states x_k and persistent hidden parameters theta, let x_(k+1)=F_theta(x_k,u_k,d_k). Let x_0, theta, disturbances, controls and allowed histories satisfy a joint admissibility predicate A. For a specified feasible policy pi, set u_k=pi_k(observation_history_k). The event-conditioned trajectory set is all jointly admissible histories ending in E (or satisfying the stated path/time-window predicate). Backward predecessor construction must preserve the same theta, disturbance constraints and policy information at every step. A state recursion that projects away those variables can be a valid outer approximation, but not an exact witness method. For any-policy possibility, an existential feasible control trajectory need not implement an information-constrained policy over all worlds. Distinguish exists-policy/exists-world from exists-policy/for-all-worlds and for-all-policy variants.

## Coverage and logic

For declared trajectory set W, I subset W subset O. One verified inner trajectory establishes possibility; excluding the target from a justified outer reachability set establishes impossibility. A property common to all outer event-producing histories is necessary for the actual event family if the family is nonempty. No candidate from a limited inner sample proves impossibility, universal necessity or optimality. To show a condition is sufficient, reason over all admissible histories satisfying it under the declared regime, not only histories already conditioned on the outcome. Keep the event predicate separate from unconditional reachability and probability. If the model or bounds are incomplete, report unknown coverage.

## Illustrative coupled example

Let inventory s0=2, s_(k+1)=s_k+1-d_k, k=0,1, d_k in {0,2}, and require s_k>=0. Target s2=0. The balance gives s2=4-d0-d1, so d0=d1=2 is the only trajectory in the stated family reaching the target. Its forward witness is s=(2,1,0). If the additional shared demand budget d0+d1<=2 holds, each high-demand step alone is feasible but the target is impossible under that joint constraint. Dropping the shared constraint changes the admissible set. This is an exact mathematical illustration, not a forecast of a real inventory or actual benchmark.

If a controller can choose an extra unit of supply, that is a changed transition/policy contract; recompute reachability. If a later observation reveals only the target, do not infer the old demand path unless the model and all constraints are known and the preimage is unique. If mechanisms differ, retain competing witnesses and a feasible discriminator rather than invent historical attribution.

## Consumer handoff

Include mechanism/version, admissible initial conditions, horizon, regime, policy/information, persistent nuisance IDs or their justified joint relation, event condition, actual witness/outer certificate, and coverage. A robust-policy consumer must not use selected adverse paths as the entire uncertainty family or compare histories of different policies as if endogenous states were held fixed. If paired worlds are not justified, use conservative bounds or keep the comparison unresolved. Use only the fields material to the claim.
