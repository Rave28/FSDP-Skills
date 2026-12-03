# Bounds, paired policy comparisons and regimes

## Sound minimax certificates

Let P be a nonempty declared feasible class of policies, and let W(p) be its policy-induced outcome histories. With a common loss definition and nonempty justified inner/outer sets I(p) subset W(p) subset O(p), the worst losses obey J_I(p) <= J_W(p) <= J_O(p), where each J is the supremum of the loss over its set. Taking infima over the same P yields lower and upper bounds on the optimal value. If constraints are instead handled separately, apply consistent policy feasibility in the bound problems; a different feasible class changes the optimization statement.

For a feasible candidate p_hat, a finite U >= J_W(p_hat) and finite B <= inf_{p in P} J_W(p) give the suboptimality bound U-B. An infimum need not be attained. A restricted policy search with an exact optimum generally gives an upper bound on the full-class optimum, not a lower bound. A solver's reported bound needs the correct model, status and scope. A negative gap is a scope/inconsistency warning, not evidence of a better-than-optimal policy.

Nonexistence: if every policy in P fails on a genuinely admissible inner family of common worlds under consistent information and constraints, then no policy in P can meet the universal objective. A counterexample to one policy is not this proof. A feasible policy on a justified outer family is sufficient; failure on an outer family may be spurious.

## Paired-policy reasoning

For common world w, let H(p,w) be the generated history for policy p. Use the same legitimate exogenous identity across policies and preserve each policy's own dynamics and observations. For loss minimization, weak within-world dominance of a over b is established by sup_w [L(a,H(a,w))-L(b,H(b,w))] <= 0. The worst-case regret relative to the better of two policies in each world is sup_w max(0,L(a,H(a,w))-L(b,H(b,w))) for a. A hindsight best-policy comparator may not itself be implementable; describe its meaning.

Example joint losses: (0,1),(2,3) versus (0,3),(2,1). Both have marginal losses A={0,2}, B={1,3}. A has worst loss 2 versus B's 3 in both. It dominates B in the first joint model but not the second; its regret relative to the better of the two is 0 versus 1. If pairing is unknown, valid marginal outer sets A,B yield conservative outer bound sup A-inf B on the difference. If this is nonpositive, dominance follows regardless of admissible coupling. Otherwise dominance remains unresolved unless a valid paired witness or other justified relationship is available.

Do not fabricate a common coupling for different interventions or distributions. If world sets differ under policies, justify a shared generative model or state that only policy-specific summaries can currently be compared. A chance constraint or expected loss requires an appropriate probability model; support sets alone do not provide one.

## Passive and interventional models

Passive support {(0,0),(1,1)} for X,Y fits both X=Z,Y=X and X=Z,Y=Z. Setting X=0 guarantees Y=0 only in the former. Keep both candidate structural mechanisms unless evidence or assumptions justify excluding one. Derive policy-conditioned reachability rather than filtering passive support by the selected action. An invariant robust in the passive model need not survive the intervention.
