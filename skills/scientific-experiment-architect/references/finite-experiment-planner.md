# Local finite experiment planner

Run `python scripts/experiment_tree.py examples/preparation.json --mode both` from the Skill directory. The helper has no third-party dependencies, network or model calls. It reads one JSON document and writes JSON to standard output. Supply only an explicitly enumerated, authorized development model. The built-in examples are public synthetic designs, not actual observations or evaluation answers.

## Input schema (version 1)

- `schema_version`: integer 1.
- `deadline`: integer 0..24 ticks; tick units must be declared by the caller.
- `worlds`: map of 1..64 immutable world IDs to target label strings. Many worlds may have the same target. Hidden physical state can change; world identity and initial target cannot.
- `actions`: map of up to 12 action IDs to positive integer durations 1..24. Duration includes preparation, actuation, measurement and delivery as represented by this atomic serial action. State-dependent durations, asynchronous or parallel actions are not modeled; a conservative fixed duration may yield only a conservative result.
- `states`: map of 1..128 state IDs to objects `{ "world": "w0", "transitions": { "action": [{"observation": "result", "next": "state"}] } }`. Every destination must belong to the same world. No action key means unavailable in that state; each present key has 1..32 possible outcome edges. Distinct edges can share an observation label but lead to different latent states. Model missing/failed outcomes explicitly. A state must encode all history relevant to allowed next outcomes, resource constraints and eligibility; the helper cannot validate Markov sufficiency or intermediate safety.
- `initial`: nonempty list of unique state IDs, including at least one for every declared world.

Names/labels are nonempty trimmed strings of at most 120 characters; use stable opaque categorical IDs, not unmodeled floating comparisons. The input size is capped at 2 MB. Unknown fields, duplicates, booleans in numeric fields and cross-world transitions are rejected. Do not supply private/protected evaluation information to an unauthorized environment.

## Execution semantics

`--mode adaptive` finds a policy minimizing worst-case elapsed ticks; `--mode fixed` finds one precommitted action sequence, allowing early stop when the target is known; `--mode both` returns both. At each history, the action must be listed in every compatible state and fit the remaining deadline. Update by union of successor states *only within the same observed outcome*. Treat each declared edge as possible (adversarial, no probabilities). If uncertainty is persistent, keep its identity in the world or state; freely reselecting fixed parameters on every edge changes the model. Repeated actions are allowed when the transition graph permits them. Fixed sequence compares one shared action at each prefix across all unresolved histories, while preserving separate belief sets for decision and early stopping.

`--max-nodes` bounds memoized subproblem expansions per mode (1..100000, default 20000); expensive exact search is only for small models. Search is exponential in the number of states and may exceed this limit or practical host resources. Use `SEARCH_LIMIT` or actual execution failure as unresolved, not as impossibility. An approximate finite discretization has no universal guarantee outside its admitted coverage.

## Output

`OPTIMAL_WITHIN_DECLARED_CLASS` returns `worst_case_ticks`, `explored_nodes`, and either a `sequence` or an adaptive `root` with `nodes`. A node contains the complete compatible state IDs and remaining ticks; either `decision`, or `action`, `duration` and map `branches` from possible observations to node IDs. This is an offline policy specification, not an execution command. A scientific operator must receive a real outcome before choosing the next node. Unexpected observations fall outside the certified model; stop and report unresolved.

`NO_POLICY_WITHIN_BUDGET` is exact only for the provided transition graph, initial set, time and policy class after completed search. `SEARCH_LIMIT` gives no optimality or infeasibility result. Malformed inputs produce `INVALID_INPUT` with exit code 2. The tool does not estimate probabilities, perform statistical power analysis, fit models, generate physical transitions, acquire data, execute instruments or prove field/safety validity. An empty initial set is invalid, never identification by vacuous agreement. See [state-changing design](state-changing-design.md) for recurrence and proof. It is appropriate to prove the result directly rather than use the helper when that is easier.
