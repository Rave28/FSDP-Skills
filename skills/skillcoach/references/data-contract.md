# Offline evidence contract v1

Use JSON examples in `../assets/`. No Python package installation is required.

## Rubric

Required fields: `schema_version: 1`, nonempty `id`, positive integer `version`, `skills` mapping skill IDs to lowercase SHA-256 content hashes, unique `gold_skills` drawn from that mapping, `threshold` in (0,1], `criteria`, and `dependencies`.

Every criterion has a unique `id`, `dimension` (`following` or `reflection`), finite positive `weight` (with a finite total within each dimension), boolean `critical`, nonempty `source` pointing to its actual requirement, and a nonempty unique list of allowed `actions`. A source string is provenance metadata requiring reviewer verification; the executable does not validate quotations against skill bytes. Criterion actions are labels assigned by a trusted collector to actual tool outcomes, never agent prose. A successful process event need not imply a favorable scientific or business result: a completed rejection audit can correctly return STOP.

Every dependency has `before`, `after` criterion IDs and boolean `artifact`. The graph must be acyclic. A true artifact flag requires at least one identical hash in the upstream `produces` and downstream `consumes` sets. This is a minimal handoff witness, not verification of every dependency input. Use separate criteria/dependencies if all of multiple inputs must be checked.

Freeze gold skills, dependencies, applicability and thresholds at task-contract creation. The engine cannot distinguish legitimately optional steps from omitted mandatory requirements. An empty criteria list is meaningful only if the task contract truly needs no such procedures.

## Trace

Required fields: `id`, `family`, `events`. Each event has unique nonempty `id`, strictly increasing nonnegative integer `seq`, `origin` (`runner` or `agent`), `kind`, and `status` (`pass`, `fail`, `unknown`). Optional keys: `action`, `skill_id`, `sha256`, `produces`, `consumes`, `text`. Other fields are rejected.

Kinds: `skill_read`, `tool_result`, `check_result`, `submission`, `claim`.

- A skill read requires `skill_id` and a lowercase content `sha256`.
- Tool/check results require a nonempty `action`.
- `produces` and `consumes` contain asserted lowercase SHA-256 strings.
- Only successful runner events before the first successful runner submission earn process credit. `selection` is a proxy from successful version-matched runner `skill_read` events, deduplicated by skill ID; stale hashes receive no gold credit. A matching read can coexist with another stale read of the same ID; the CLI does not decide which content was used. No separate selection, exposure or comprehension event exists. Missing observation is not necessarily omitted behavior. Do not manufacture events or weaken the frozen contract.
- Following accepts matching tool/check results. Reflection requires matching check results. Intentions and claims never earn procedural credit.
- For dependencies use the latest successful matching event. This conservative policy can reject valid workflows with unrelated retries or branches; normalize task instances carefully and do not claim general DAG execution support.

The engine has no signature validation, artifact retrieval, raw-log adapter, model client, online collector or semantic judge. All file inputs are trusted evaluation inputs. Do not upload sensitive traces to an external model without authority. No script named by a trace is executed.

## Outcome, eligibility and evolution

Verifier file: only `{"status":"pass"}`, `fail`, or `unavailable`. This input never changes the meta score. Omitted file means unavailable. The outcome must come from a separately maintained checker for substantive validation. A supplied verifier value is an assertion: the executable neither runs nor authenticates the checker nor binds its result to the final artifact. Inspect the actual execution and final evaluated revision if the outcome matters. `training_eligible` is a proposed filter decision, not training execution or permission.

Patch: `base_hash`, `criterion_id`, `add_action`, `source`. Compute `base_hash` using the script's canonical `digest(rubric)`. Only one action alias is added and version incremented. Check alias semantic equivalence outside this engine.

Calibration/validation: arrays containing `trace`, boolean `expected_process_eligible`, and `label_source`. The gate rejects duplicate trace IDs or identical event arrays even under renamed IDs. It cannot detect semantic near-duplicates or prevent copying with changed event names/times. Enforce task-family separation and audit provenance outside the engine.

Gate acceptance requires no newly accepted negative example, no previously correct decision becoming incorrect, and at least 0.02 absolute accuracy gain. A tiny or synthetic set cannot establish generalization. CLI emits a decision only; it neither overwrites the active rubric nor applies a change to an agent.

Exit codes: 0 successful report (including a low-scoring trace); 2 invalid input/I/O; 3 valid but rejected proposal. `--out` must differ from every input path. JSON duplicate keys and nonfinite constants are rejected.
