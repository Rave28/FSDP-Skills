# Refinement by changing an operative relation

Use on a supplied idea when its intended consequence is clear enough to develop. The transformation here is not general brainstorming or mandatory adversarial review. Improve the actual causal or mathematical structure. Retain the original goal and distinguish a repaired construction from an explicitly changed problem.

## Optional refinement moves

- Change a hidden relationship rather than increasing a component's capacity: e.g., coupling, ordering, coordination, or feedback.
- Separate the desired function from the implementation assumed to be necessary. Construct an alternate realization with a preserved property or explicitly weaker property.
- Change where/when information becomes available, without granting access that the system lacks. Check whether the new operation is implementable before the decision.
- Refine a hypothesis by exposing which observation or consequence its mechanism predicts differently from a rival, and keep the unresolved assumptions visible.
- If an original representation suppresses a material distinction, preserve that distinction or add a lawful primitive. Show the effect on the target, not just on a surrogate.

These are optional directions. Do not require all of them, or duplicate a specialist's full procedure. A strong direct improvement is sufficient. When a useful change is found, preserve its mechanism, conditions, consequence and failure boundary.

## Worked mathematical/engineering example: replace redundant independence with coordinated coverage

Given idea: use multiple independent random inspections to make discovery of a hidden item more likely. Refine it without increasing the number of inspections. The desired outcome is detecting one fixed but unknown occupied slot. There are n >= 1 slots and 1 <= r <= n inspections. Each inspection examines one slot exactly, detection at that slot is perfect, and the item location is fixed before and independent of the randomized plan. Compare both mechanisms with the same r inspections; no probability distribution over the item location is required for the per-slot guarantee. Each individual inspection has a uniform marginal over the n slots.

Original mechanism: choose r slots independently and uniformly, with replacement. For any fixed occupied slot j,

    P_hit_ind(j) = 1 - (1 - 1/n)^r.

Refinement: generate a shared uniform random permutation of the n slots and let inspection i examine its i-th entry, for i = 1,...,r. Each inspection remains marginally uniform, but the joint law now forbids duplicate slots. Exactly r distinct slots are examined. Each fixed j belongs to this prefix with probability r/n:

    P_hit_coord(j) = r/n.

This improves the detection probability without changing the observation count, the marginal choice probabilities, or the detection target. The inequality follows from the union bound for independent draws; it is strict for n > 1 and r > 1, since simultaneous hits have positive probability and are counted twice by the sum of individual probabilities. For r=1 the two mechanisms coincide. For n=1,r=1 both hit with certainty.

Sharpness for a target fixed before randomization: let S be the set of distinct slots inspected under any randomized preplanned mechanism with at most r inspections. For each j define p_j=P(j in S). Then sum_j p_j=E|S|<=r, so min_j p_j<=r/n. The coordinated construction makes all p_j=r/n, attaining this worst-slot upper bound. The optimum here concerns preplanned randomized perfect inspections with no other location information, not arbitrary adaptive sensing or targeted search with a known distribution.

Consequential change: preserve each inspection's marginal behavior while redesigning dependence between inspections. This changes the combined capability. It is standard sampling without replacement and elementary coverage reasoning, not a novelty claim. It can inspire designs for distributed sampling, search, scanning or test assignment only if the target-side assumptions and coordination mechanism fit.

Limits and useful alternatives: a shared preplanned assignment must be realizable; if inspectors cannot share an assignment or seed, a no-overlap guarantee cannot be assumed. If an adversary observes S and then places the target, any r<n leaves a missable slot. If detection is imperfect, failed scans may create a role for revisits; the perfect-detection theorem does not rank those new designs. If r>n, the distinct-slot design as stated is infeasible; a new plan is required. If accessible slots or deadlines differ across inspectors, preserve joint feasibility before asserting that a permutation works. The independent design may remain relevant in other information/access regimes.

## Scientific hypothesis example: distinguish mechanism from evidence

Given hypothesis: increasing a treatment dose improves an observed response because it accelerates the desired reaction. The original observation alone could also be explained by changed detection gain, saturation, or a nuisance pathway. If the response is modeled as y=g*f(d), a dose-dependent g(d) can mimic changes in f(d). Refine the hypothesis by stating the proposed reaction mechanism and a credible rival, with their predicted observations under a feasible independently calibrated measurement or intervention. Treat calibration and access as assumptions until justified. Do not assert that a proposed discriminator is available or that the rival is refuted without a model-specific argument and evidence. This is a question-generating refinement, not empirical validation.

## Construct a compensating change from a rejected design

Use when a proposed refinement has a useful mechanism but violates a protected equality, balance, or coupled constraint. Retain the particular violated relation and, when defined, its direction and magnitude; a failure category or aggregate score is not a causal diagnosis or an actionable residual. If different mechanisms could produce the observed violation, inspect the relevant evidence or use a distinguishing case before assuming its cause. Work with a rejected design offline or symbolically; never activate it merely to observe a violation.

Instead of trying arbitrary pairs of failed ideas, derive a compensation requirement. Let the feasible baseline be x0, the protected equality be A x = b, and available design directions be d1,...,dk, in the same coordinates, units and operating regime. Their residuals are r_i = A d_i. Seek permitted amounts alpha_i such that sum_i alpha_i r_i = 0, with at least one nonzero useful direction. For a fixed proposed change, fix its coefficient and solve for the compensators. Construct x = x0 + sum_i alpha_i d_i; check the actual domains, bounds, other constraints, and whether the original objective improves. If coefficients must be nonnegative, the relevant residual must lie in the admissible cone of compensating directions, subject to all coefficient and state bounds. A zero residual alone may produce no useful change. Do not infer feasibility from opposite signs in one constraint while ignoring others. If no useful compensator exists in the available class, retain that scoped obstruction or construct a genuinely different mechanism.

For nonlinear or sequential changes, derive the actual composed residual rather than adding independent residuals. Example: g(x,y) = x+y+xy, g(0,0)=0. Changes (1,0) and (0,-1) give residuals +1 and -1, yet their sum gives g(1,-1)=-1, not zero. Use exact composition, an explicitly bounded approximation with sufficient margin, or a different construction. Even if the final state is valid, do not execute an invalid intermediate state; if continuous preservation is required, construct and check an admissible path or genuinely atomic operation. An abstract coordinated design is not implementation permission.

### Worked example: change dispersion while preserving total probability and mean

Start with a random variable concentrated at m. Suppose the admissible values include a < m < b. A proposed redistribution of alpha units of probability from m to a preserves total probability but changes the mean by -(m-a)alpha. Moving beta units from m to b also preserves total probability but changes the mean by +(b-m)beta. Either unilateral change violates the fixed-mean requirement when its amount is positive. The residuals construct the pairing: (m-a)alpha = (b-m)beta. Parameterize the amount moved by t in [0,1]:

    p(a) = t (b-m)/(b-a)
    p(m) = 1-t
    p(b) = t (m-a)/(b-a)

All probabilities are nonnegative, sum to one, and give mean m. The variance is t (m-a)(b-m), strictly larger than the original zero variance for t>0. This coordinated family can realize every variance in [0,(m-a)(b-m)] with those three available values. The upper bound is sharp even among all distributions supported on [a,b] with mean m: (X-a)(b-X)>=0 implies E[X^2]<=(a+b)m-ab, hence Var(X)<=(m-a)(b-m). The endpoint distribution at t=1 attains the bound. If the endpoints are unavailable, the support differs, or additional constraints forbid the redistribution, the construction may not apply. The straight path in t preserves the two declared equalities and nonnegativity, but a real system must be capable of that coordinated transfer.

This is the familiar mean-preserving spread principle and an elementary sharp variance bound, not a claim of originality. The transferable move is constructing a new operating direction from the detailed reasons why isolated revisions violate the contract, not relaxing the contract or simply retaining every rejected idea. It can support hypothesis or mechanism refinement where balance constraints have a usable residual representation. For mere performance trade-offs without a hard equality, do not invent one; use the actual objective and feasibility relation. No universal claim about optimization, model creativity, or physical performance follows.

Source inspiration (static code inspection): Awesome AI Apps, pinned commit 147939c6022029d2ea3caf425f46539df034e372. Nebius Autoresearch's `nebius_agent.py` (`_build_prompt`, `_evaluate_proposal`) uses one focused proposal, benchmark acceptance/rejection, and history. WFGY LLM Debugger's `main.py` (`build_system_prompt`, `run_debug_session`) maps a failure description to a prescribed primary category and minimal structural fix. Neither implements the compensating-direction construction above. The reference deliberately transfers a bounded design idea, not their code, forced classification, raw external prompts, benchmark objective, or rollback commands.

## Evidence boundary and transfer

The coverage theorem rests on the explicit counting/probability derivation. Finite enumerations support examples, not a new general law or a comparison of models. If the input idea is already effective, the constructive change can improve a different desired property without manufacturing a failure. Distinguish the new mechanism from any new problem it introduces. For a scientific-to-product transfer, retain mathematical validity and separately investigate physical implementation, reliability, adoption and permissions. Never require commercialization for theoretical value.
