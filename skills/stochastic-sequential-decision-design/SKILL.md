---
name: stochastic-sequential-decision-design
description: Construct attainable stochastic policies when choices must adapt to observations,
  rewards and failure probabilities over time. Use for finite-horizon risk-constrained
  Markov decisions, exact nondominated risk-reward frontiers, contingent history policies,
  and initial randomization between feasible policy witnesses. Distinguish pathwise
  feasibility, probability budgets, expected reward, information timing, known model
  law and actual performance. Not generic forecasting, Bayesian model fitting, robust
  worst-case control without probabilities, single-action ranking or authorization
  to deploy a policy. Also use for finite partial-observation belief/history policies
  with hidden absorbing failure and joint state/observation laws.
  Also use for conditional risk caps at declared observation-history checkpoints.
---

# Stochastic Sequential Decision Design v1.1

Construct an actual nonanticipative policy and its attainable tradeoff, not just a comparison of policies with hindsight.

## Bind the decision law

Specify states, actual observations, actions available at decision time, transition law, shared latent parameters, rewards and terminal accounting, failure event, horizon and hard constraints. Distinguish an admitted probability distribution from an uncertain set of laws. Include relevant resource levels and accumulated constraints in state when justified; do not discard history that changes transitions or feasibility. For partially observed dynamics use belief/history with a justified update law; do not expose the hidden state to the controller. Do not infer probability limits from arbitrary scenario counts.

## Construct the frontier

- For a finite fully observed Markov model with additive transition and terminal reward, first-entry failure that stops execution, and a fixed horizon, associate each state and remaining horizon with attainable (failure probability, expected reward) pairs and policy witnesses. Compose a common current action with one admissible child policy per observable successor. The action must precede the random transition. Remove only weakly dominated pairs with identical future continuation scope; do not maximize reward separately from risk on different policies.
- Compute the exact nondominated frontier using rational arithmetic when practical. For a stated unconditional risk cap, choose the highest attainable reward whose risk is at most the cap. Return an infeasibility obstruction only if the search completes; exhaustion of a computation budget is not infeasibility.
- If an independent initial random seed is explicitly allowed, form the upper concave hull of deterministic policy outcomes. A mixture of at most two complete contingent policies attains the optimal value under a single expected risk inequality in this finite class. Remember the seed through the selected policy. This is not a per-seed guarantee, conditional risk constraint, or authorization to randomize real decisions. Distinguish zero-risk, unconditional chance constraints and hard resource constraints.
- Preserve history-dependent policy witnesses even when the state law is Markov: different histories reaching the same state may induce different remaining decisions. A single Markov action rule without a risk/history state can be insufficient. An exact quotient preserving dynamics for a restricted observation class may change the attainable deterministic-policy frontier if it removes observable randomness. Check the information class before using a reduction.

## Optional exact local helper

Run `python -B scripts/policy.py examples/contingent.json`, `examples/randomized.json`, or `examples/infeasible-risk.json`. Read [finite policy contract](references/contract.md) for the recurrence, output DAG and limits. The standard-library implementation uses the supplied fully observed finite law, distinct successor states and deterministic transition rewards. It returns exact frontiers and optional initial mixtures. No network, live experiment or real-world control action.

Return the nonanticipative policy, explicit chance and reward calculation, admissible information and randomization class, comparator, scope of optimality or genuine blocker. Robust Intervention Designer owns worst-case policies without justified probabilities and other robust dynamic constructions; Scientific Experiment Architect owns experiment preparation and decision-value acquisition; Bayesian Model Construction owns probabilistic model inference; Inventory & Production System Design owns replenishment-specific state dynamics. Invoke a neighboring owner only for a separate necessary operation.

## Partial observation and hidden failure (v1.1)

When the actual state is not directly visible, build the joint next-state/observation law. A controller must choose a common action eligible in every positive-probability hidden state, before the next observation. Propagate the exact conditional belief after each observed outcome; preserve observation histories and the actual reward availability (encode any observed reward as part of the observation). Compute risk and expected reward together over complete policy trees, not independently optimized children or clairvoyant true-state decisions. If a failure event is not immediately observed, use an absorbing failure flag and preserve its probability through subsequent decisions; do not terminate a hidden branch as if the controller knew it had failed. A final failure probability equals first-entry risk only under absorption. Read [partial-observation policy contract](references/belief-policy-contract.md). Run `python -B scripts/belief_policy.py examples/belief-perfect-probe.json`, `examples/belief-uninformative-probe.json` or `examples/belief-noisy-probe.json`. Return the nondominated deterministic history frontier, policy DAG and permitted initial mixture. A risk limit is unconditional, not per-history or per-seed; input support defines hard action eligibility. This finite known-law construction does not learn a model or provide a general POMDP solver for continuous/unknown states. Preserve the existing fully observed `policy.py` helper. Information Privacy & Disclosure owns release-law qualification when observations expose protected distinctions.

## Conditional observation-history risk checkpoints (v1.2-local)

When a root chance constraint is not the actual information-conditioned requirement, use [conditional risk checkpoints](references/conditional-checkpoints.md). Run `python -B scripts/conditional_risk.py examples/checkpoint-risk.json`. Cap each positive-mass history at the declared time by its conditional terminal failure risk, including already-realized hidden failure. Reject inadmissible child continuations before Pareto pruning; preserve exact time, belief, risk and reward in the policy witness. This separate deterministic finite operation does not change unconditional or mixture semantics. An observed failure can force a checkpoint risk of one; do not impose that restriction unless intended. A search limit is unresolved, and the model law is assumed.
