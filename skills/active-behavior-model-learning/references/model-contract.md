# behavior.py: input and result contract

Python 3.10+ standard library. Run from the Skill folder `python -B scripts/behavior.py input.json`, or pipe JSON to stdin. The helper only reads supplied local JSON, writes JSON to stdout, and performs no network/device actions. Nonzero exit INPUT_ERROR means malformed/unsupported input. It does not validate the actual reset, independence, physical preparation, source identity, state bound or authorization. Keep those in an external experiment ledger (template below). Unknown fields and duplicate JSON keys are rejected. Caps: 1..6 distinct input symbols; 1..20 states for supplied models; up to 128 inputs per trace, 100 characters per symbol, 20,000 trace records, 100,000 prefix records, 8 MiB CLI input. Output symbols are nonempty strings (not implicit numbers or booleans). Do not use a timeout or missing observation as an output unless it is a defined, actually observed symbol under the model. All model rows must contain a transition for every input. Array order defines input ordering; state IDs are integer row indices. No output on reset is modeled; encode such observation separately or choose a Moore/other model.

## demo — explicit synthetic reference

    {"mode":"demo","target":{"alphabet":["a"],"initial":0,"transitions":[[[1,"low"]],[[1,"high"]]]}}

`target` is a Mealy table. Each transition is `[destination_state, output_symbol]`. Optional `max_queries` (1..10000), `max_rounds` (1..200). The learner's interface consists of trace responses and counterexample words; a separate synthetic oracle compares candidate and supplied reference exactly. Return `EXACT_REFERENCE_EQUIVALENCE`, hypothesis, round counterexamples, witnessed lower bound, query log, count of fresh membership queries, actual synthetic input steps and cached prefix count. `SEARCH_LIMIT` is unresolved. Not a genuine live black box or an efficiency benchmark.

## plan — external observations only

    {"mode":"plan","alphabet":["advance","sample"],"state_bound":3,"traces":[{"word":["sample"],"outputs":["low"]}]}

A trace is the complete input and output word from the same verified reset, one output per input. Append only actual observations from the fixed target/abstraction. Long traces also establish their prefixes. Conflicting duplicate/prefix responses produce `TRACE_CONFLICT` with the first conflicting prefix; no deterministic model follows. `state_bound` (1..20) is optional, an independently justified upper bound, not the desired answer. Alternatively `extra_depth` (0..19) generates an exploratory W-style suite assuming that many additional states for test generation only; cannot claim equivalence from this setting. Do not supply both. Optional `max_rounds` (1..200). Rebuild from the complete ledger at each call; no hidden persistent state. Asking a word is not executing it. If actual observation is unavailable or disallowed, stop without inserting a prediction.

- `NEED_QUERY`: obtain the full trace of the returned `word` after a valid reset; `phase` is observation_table or conformance. At conformance a hypothesis and table witnesses may be supplied; they are not certified against the unknown target.
- `CANDIDATE_ONLY`: closed consistent minimal table hypothesis matches all supplied prefixes, no conformance suite requested. Not necessarily the unique or true model.
- `FINITE_SUITE_AGREEMENT`: every generated exploratory suite word agrees, no justified target state bound supplied.
- `CONDITIONAL_BOUNDED_EQUIVALENCE`: every required suite trace agrees, conditional on actual stable deterministic complete resettable target with declared state bound, comparable alphabet and correct output traces. `suite_size` counts distinct words including epsilon, not physical experiments. Verify the bound separately. Failure of a premise invalidates transfer to the real system.
- `STATE_BOUND_CONFLICT`: enough pairwise different completed row signatures already contradict the supplied state bound under reset/determinism premises. Includes witnessed lower bound, access histories, suffixes and observed row signatures. It does not show which premise is false.
- `SEARCH_LIMIT`: no complete claim. The conservative raw suite count is capped at 20,000 before deduplication; this can stop a suite whose deduplicated size would fit. Other caps apply to table refinement and word lengths. Internal errors are not scientific results.

Where supplied, `witness_histories`, `witness_suffixes` and `witness_rows` are ordered aligned arrays; each row is a list of residual output words for that history and each suffix. A user can check against the recorded prefix traces. `rounds` contains conjecture sizes and observed/predicted counterexamples, not hidden states. Do not equate `state_lower_bound` with an upper bound; for a finite sample it only follows from measured witnesses.

## compare — exact two-model relation

    {"mode":"compare","left":{...},"right":{...},"left_history":[],"right_history":["advance"]}

Both tables must use identical ordered alphabet. Histories are optional and default to epsilon; compare future outputs after their respective reached states. Return `DISTINGUISHING_SUFFIX` with shortest word and both output traces, or `EXACT_MODEL_EQUIVALENCE` within the supplied models. Use it to design a safe actual contrast, not to claim its predicted output was observed. See `examples/history_contrast.json` for valid JSON.

## Experiment ledger (external, not script input)

Keep target identity/version, configuration and permitted input subset, concrete command mapping, output coding/units and observation window, reset preparation and repeatability evidence, sequence ID and exact words, measured output and source locator, observation quality, time/availability, actions not executed and reason, and scope of any state bound with independent justification. Distinguish simulation, real executed trace, forecast, and missing. If target/reset/abstraction changes, start a new ledger or justify a bridge; do not reuse a cached response from a different version. For unsafe words, partial input availability or reset-free experiments the full-alphabet deterministic guarantee is inapplicable; design an explicit safe experiment model instead.
