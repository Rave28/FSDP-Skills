# Exact finite decision experiment planner

Run `python -B scripts/decision_experiment.py examples/decision-routing.json` or substitute a user-supplied JSON model. The standard-library script uses Fraction arithmetic and no network, model calls, data fitting or external execution.

## Schema

Top-level object exactly `worlds`, `decisions`, `experiments`, `budget`.

- `worlds`: 1..12 objects exactly `id`, `prior`. Priors nonnegative and sum exactly to one. A zero prior excludes that world from the Bayesian guarantee; do not hide possible worlds this way. Include persistent common causes as part of the world when necessary.
- `decisions`: 1..12 objects `id`, `loss` (one nonnegative value per world in declared order). An abstain decision can be supplied as an ordinary loss row. Loss is the scientific target/decision criterion; no default cost is inferred.
- `experiments`: 0..6 objects `id`, `duration`, `penalty`, `outcomes`, `likelihood`. Duration is integer 1..30 including outcome delivery. Penalty nonnegative in same units as terminal loss (0 if unwanted). Outcomes: 1..4 distinct IDs. Likelihood: one row per world, one probability per outcome; every row sums exactly to one. Include missing/invalid measurement outcomes rather than conditioning on successful reads. Each experiment can be used once, with all listed unused experiments feasible if they fit the remaining budget. Repeated measurements require separate explicitly modeled IDs. Conditional independence of distinct readouts given the static world is a substantive premise; the tool cannot verify it.
- `budget`: integer 0..30, hard pathwise time budget (not expected budget).
- IDs: 1..64 ASCII alphanumeric/dot/underscore/hyphen characters; distinct within their own roster. Rationals: integers or strings e.g. `"1/3"`, `"0.125"`; no floats or bools; nonnegative values <= 1,000,000 and reduced denominator <= 10,000,000 with at most 7 digits per component. JSON <=262144 bytes, duplicate keys rejected; unknown fields rejected. Bounds are implementation limits, not physics.

## Outputs and algorithm

`EXACT_FINITE_OPTIMUM` means the adaptive and fixed-order optima are complete within the supplied finite model and budgets. `prior_stop` is the optimal terminal decision without more observations. `one_step` includes EVSI (nonnegative terminal loss improvement), net gain including penalty, common posterior-optimal decisions, and a one-step policy. `greedy`, `adaptive`, `fixed` are recursively rendered policies. Each node gives `terminal_loss`, `expected_penalty`, `expected_time`, and `value` (loss + penalty) conditional on that history, as exact rational strings; each measurement branch has its conditional probability and next policy. Stops give an optimal action and all terminal minimizers. Zero-probability branches are omitted; they are not real-world evidence of impossibility. Tie-breaking minimizes expected elapsed time for adaptive/fixed policies among equal objectives, then deterministic input order; greedy uses highest positive net gain per time and input order on ties. `fixed_schedule` is the precommitted order; only stopping is contingent, not skipping/reordering. `fixed_schedules_examined` counts feasible orders, including the empty order. `adaptive_gain` = fixed value - adaptive value; `greedy_gap` = greedy value - adaptive value. These are model-conditional differences, not measured method uplift.

The adaptive dynamic program memoizes posterior/unused set/time states, and the fixed-order calculation memoizes posterior/suffix. Each chosen policy is nonanticipative and fits budget on every supported branch. `--state-limit` (1..500000, default 100000) caps the sum of previously uncached greedy, adaptive and fixed subproblems. `SEARCH_LIMIT` (CLI exit 3) preserves completed stages and omits unfinished optima/comparisons. It is not evidence of impossibility. `INVALID_INPUT` (CLI exit 2) rejects malformed/incompatible input; no inference from that status. A complete result exits 0. Limit is a work-count bound, not a wall-clock or memory service guarantee.

## Public examples

| Model | Adaptive value | Best fixed value | Greedy value |
|---|---:|---:|---:|
| `examples/decision-routing.json` | 0 | 1/4 | 1/4 |
| `examples/decision-noisy-routing.json` | 1/8 | 1/4 | 1/4 |
| `examples/decision-rare-fault.json` | 423/5000 | 423/5000 | 1/10 |
| `examples/decision-xor.json` | 0 | 0 | 1/2 |
| `examples/decision-shared-noise.json` | 1/10 | 1/10 | 1/10 |

All examples are constructed mathematical models. The older `experiment_tree.py` remains unchanged and owns the deterministic worst-case identification/time problem with state-changing actions. Do not use this new tool to model unknown state-dependent availability, destructive experiments, repeated latent interventions, continuous inference, priors inferred from uninspected evidence, or proof of field performance. The source notes and acquisition reference describe the assumptions and derivations.
