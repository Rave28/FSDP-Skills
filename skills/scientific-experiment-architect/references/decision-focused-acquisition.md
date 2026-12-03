# Decision-focused adaptive experiments

## 1. Define a scientifically meaningful terminal loss

Let the latent world be w (include target, nuisance, shared calibration and persistent noise). Let p be its justified prior/posterior. The finite admissible terminal decisions d have losses L(d,w), including a refusal/inconclusive choice if it is substantively meaningful. For a quantity-estimation task, choose an estimand and an appropriate loss; the helper accepts only a finite decision set, not a continuous estimator. If priors or loss trade-offs are uncertain, retain a family and report sensitivity or use a robust design; a Bayesian optimum does not establish a frequentist or worst-case guarantee.

Define R(p) = min_d sum_w p(w)L(d,w). For an observation e with likelihood K_e(o|w), let m(o) = sum p(w)K_e(o|w) and p_o(w)=p(w)K_e(o|w)/m(o) for m(o)>0. The expected value of sample information (EVSI), ignoring acquisition penalty, is

R(p) - sum_o m(o) R(p_o).

It is nonnegative because one could ignore the observation. For finite decisions the following exact equivalence is useful:

EVSI=0 iff the sets of posterior-optimal decisions over all positive-probability outcomes have a common element. Such a common element is necessarily prior-optimal. In fact if EVSI=0 every prior-optimal decision remains posterior-optimal on every positive branch: for a prior minimizer d*, the sum of the nonnegative terms m(o)[E(L(d*,w)|o)-R(p_o)] is zero. Conversely a common posterior minimizer achieves equality after summing. The helper returns their intersection.

Zero EVSI is a statement about current terminal decisions, not statistical independence or future experiment value. Entropy reduction about the whole world, or even about the target, need not produce immediate decision improvement. A redundant measurement whose likelihood is identical on all supported worlds leaves the posterior unchanged; in a static model with conditionally independent readouts, nonnegative penalty and positive duration it can be omitted without worsening the optimum. This argument does not apply when measurement enables new actions or changes physical state; use the existing state-changing model there.

## 2. Look ahead with explicit resources

For the static world, conditional independence of distinct listed observations given w, one use per experiment, nonnegative acquisition penalties c_e in terminal-loss units, positive durations tau_e including delivery, and hard pathwise remaining budget B, the recursion is

V(p,S,B) = min {R(p), min_{e in S: tau_e<=B} [c_e + sum_o m_e(o) V(p_o,S\\{e},B-tau_e)]}.

Induction on |S| proves the optimum: each feasible deterministic policy either stops or chooses a feasible first experiment and a continuation on each observed outcome. Randomizing among these choices cannot improve their minimum expected value. No decision sees the true hidden world. A fixed ordered schedule uses the identical recurrence with only its next experiment permitted and may stop on any observed branch. Search all feasible ordered subsets for the optimal fixed schedule; this includes batch schedules and gives a stronger comparator than requiring every scheduled measurement to run. Since fixed schedules are a subset of adaptive policies, V_adaptive <= V_fixed <= R. Tie-break on smaller expected elapsed time; the hard budget is never an expected-time constraint. A greedy policy maximizes positive immediate (EVSI - penalty)/duration and stops if none is positive; no universal approximation guarantee is implied.

If each observation can depend on previous interventions or shared history even after conditioning on w, the static factorization is not valid. Expand the latent world to represent persistent common variables only if the resulting conditional independence is justified. For actual state-changing experiments, use a controlled transition/observation model and derive a separate recursion on beliefs over the evolving state. Do not silently route a stochastic state-changing system to this helper.

## 3. Construct routing measurements and quantify their value

Let J be one of m possible measurement regimes (prior probabilities pi_j). Target Y is binary, balanced and independent of J. Probe j returns Y exactly when J=j, otherwise a missing symbol. A routing measurement reveals J, costs 1 time unit, each probe costs c>1, budget c+1, penalties zero. Without acquisition, terminal 0/1 loss is 1/2. Routing alone is independent of Y and has EVSI=0. A fixed ordered schedule can include at most one probe, even with optional stopping. Its optimal loss is (1-max_j pi_j)/2: choose the most probable regime, and if the result is missing use a Bayes guess. Adaptive routing followed by probe J has loss 0. The gap is therefore exact for this family, not evidence that real instruments meet the channel model.

For two equally likely regimes and a symmetric routing measurement correct with probability r>=1/2, budget 3, probe durations 2, route duration 1, the optimum adaptive loss is (1-r)/2 at zero penalties, with fixed loss 1/4. A route alone cannot change the target posterior. Probe first cannot follow a wrong-route probe with another probe within budget. Routing followed by the posterior-most-likely probe is optimal. If the routing penalty is c_r and the probes are free in loss units, the optimal objective is min{1/4, c_r+(1-r)/2}; the route is strictly preferred iff c_r < (r-1/2)/2. At budget 4 a fixed pair of probes already achieves zero loss with free probes. The formula assumes the route readout itself does not reveal Y and the failure/erasure mechanism is target-independent.

Physical idea: a cheaply observable coupling regime may tell which of two specialized sensing channels will respond to a fault. First characterize channel cross-talk, wrong-route error, missing symbols, stability of regime during the experiment, and timing. The proof says which measurements would be valuable under these conditions; it does not certify a sensor.

## 4. Two weak measurements may be worth acquiring together

Rare binary fault prior 1/10, symmetric diagnostic sensitivity/specificity 4/5, two distinct conditionally independent readouts, equal misclassification loss 1, acquisition penalty 1/100 per readout, duration 1 and budget 2. One positive gives posterior odds 4/9, so the optimal decision stays normal regardless of the first outcome and immediate EVSI=0. Two positives give odds 16/9. Stop after a negative, acquire the second readout after a positive, declare fault only on two positives. Error = (9/10)(1/5)^2 + (1/10)[1-(4/5)^2] = 9/125. First-positive probability 13/50. Expected time = 63/50; expected penalty = 63/5000. Total expected loss plus penalty = 423/5000 (0.0846), compared with 0.1 for greedy/no measurement. A fixed ordered two-probe schedule with optimized stopping ties the adaptive optimum; the advantage is lookahead, not adaptive choice.

Adverse model: keep the same prior and marginal sensitivity/specificity, but force both probes to share the same persistent error. Split each target world into positive/negative readout subworlds, with masses 18/25, 9/50, 1/50, 2/25. Given those worlds the channels are deterministic and conditionally independent. Repetition returns the same signal; the optimal policy stops with loss 1/10. The independent and shared-error models agree on both single-probe marginals. A proposed calibration should measure joint errors within the same target regime rather than just repeating the marginal validation.

Another complementary pair: let two independent fair latent bits B1,B2 define target parity B1 xor B2. Measuring either bit alone has zero EVSI; both determine the target. No greedy rule that stops at zero singleton EVSI can solve this case, although the best fixed schedule can. This disproves a universal greedy guarantee, not adaptive submodularity under its own assumptions.

## 5. Extend only when the question requires it

For uncertain priors, compare a frozen selected policy on rival priors/likelihoods (re-evaluate every branch; guard zero-probability branches) or optimize one robust policy over a justified family. Separate model-specific optima from the attainable shared-policy guarantee. Where a high-stakes decision needs a bound on worst-case harm or frequentist error, put that constraint into the design; the exact expected-loss planner does not enforce it. Treat a scientific cost/penalty as a declared trade-off, not an invented financial objective. Set penalty to zero when only a hard budget and scientific loss matter. If no defensible probabilities exist, use compatible sets and worst-case experiment design. For sequential confirmation, predeclare error control or use a valid sequential procedure; a Bayesian stopping rule alone does not control Type I error under optional stopping.
