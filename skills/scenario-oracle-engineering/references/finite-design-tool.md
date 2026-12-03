# Bounded exact helper: oracle_design.py

Run with the available Python 3.10+ interpreter, no third-party libraries, network, model calls, or candidate execution:

    python -B scripts/oracle_design.py examples/response-anchor.json
    python -B scripts/oracle_design.py examples/fault-diagnosis.json
    python -B scripts/oracle_design.py examples/constrained-interactions.json

The command accepts one JSON filename or `-` for stdin and emits one JSON result. Invalid input emits `INVALID_INPUT` and exits 2; all analyzed outcomes exit 0, including inconsistency or search limits. Inspect the status, not only the exit code. All identifiers and domain values must be nonempty strings (use a documented injective encoding for numerical, typed or structured values; "1" is not implicitly an integer). Duplicate labels, duplicate keys, duplicate relation rows, nonfinite JSON constants, out-of-domain and unknown values are rejected. The script neither validates a scientific relation nor executes the proposed checks. Construct its tables from admitted definitions/evidence or explicitly labeled hypotheses, keeping evaluator-only truth private. No external model inference. No claim of scientific priority.

## Mode `closure`

Required fields: `mode: "closure"`, `variables` (map id to distinct categorical values), `checks` (list of relation objects), `target` (ordered nonempty list of variable ids). Optional `background` relation list, `candidate` partial or complete value map, `max_subsets`. A relation object has precisely `id`, `variables` (ordered distinct ids), and `allowed` (list of distinct tuples encoded as lists, in that order). An empty allowed table is a contradiction, not missing information. Unlisted tuples are forbidden. Multiple checks may have identical semantics but distinct IDs. No unlisted domain values are admissible. Background is the universe restriction and is not optimized away.

Example:

    {"mode":"closure","variables":{"a":["0","1"],"b":["0","1"]},
     "checks":[{"id":"equal","variables":["a","b"],"allowed":[["0","0"],["1","1"]]}],
     "target":["a","b"]}

The result has exact `background_count`, `survivor_count`, joint `target_values`, up to two complete contrasting `target_witnesses`, and `status`: `IDENTIFIED`, `AMBIGUOUS`, `EMPTY_BACKGROUND`, or `INCONSISTENT_CHECKS` when enumeration finishes. No certificate when empty. `full_basis` and `target_basis` minimize check count for preserving the full admitted acceptance set or the joint target projection. `leave_one_out` gives how many vectors are newly admitted on deleting each single check and one concrete witness when present. Single-deletion redundancy does not imply all such checks can be simultaneously deleted. A candidate gets `NO_COMPATIBLE_COMPLETION`, `INCOMPLETE_COMPATIBLE`, `COMPATIBLE_WITH_CHECKS`, or `REFERENCE_UNRESOLVED`; compatibility is scoped to the given tables. The target values are sorted lexicographically as strings, not numeric order.

## Mode `suite`

Required fields: `mode: "suite"`, `worlds` list of objects (`id`, `kind`, and `diagnosis` for `FAULT` only), `checks` list (`id` and `outcomes` mapping every world id to a verdict). At least one `ACCEPT` world is required. `diagnosis` names the desired fault class, not necessarily the implementation name. Allowed verdicts `PASS`, `FAIL`, `UNKNOWN`, `NOT_APPLICABLE`. Optional `max_subsets`.

Exclude any check that does not have known PASS on every accepted world (report these worlds and verdicts). A known FAIL covers a supplied fault; known opposite PASS/FAIL covers a fault pair in different diagnostic classes. Unknown and inapplicable verdicts cannot prove either. Return `detection` and `detection_and_diagnosis` separately; both have selected checks, required/covered counts and explicit uncovered requirements. `UNCOVERED` means the whole eligible offered family lacks known coverage for at least one required distinction; it is not impossibility under every future check. If no faults are supplied, the empty suite is optimal for an empty requirement, not evidence of absence of real defects. Matrices may be predicted or observed; provenance is external to this helper and must be stated by the user/agent.

## Mode `cover`

Required `mode: "cover"`, `factors` map of factor domains, `strength` positive integer up to factor count. Optional `admissibility` relation list and `max_subsets`. Fully enumerate the finite Cartesian domain and retain all rows satisfying the admissibility tables, then cover each feasible t-way projection. Output `admissible_scenarios`, `feasible_interactions`, `excluded_interactions` (all t-tuples minus extendible ones), a per-projection cardinality lower bound `size_lower_bound`, `scenarios`, `covered_interactions`, and `size`. `EMPTY_ADMISSIBLE` is not vacuous coverage. For 18 or fewer admissible rows minimize count exactly (subject to limit); otherwise construct a deterministic greedy full cover and label `FEASIBLE_GREEDY`, not optimum. This measures input coverage, not correctness or fault detection. Do not apply a claimed minimum across unmodeled physical constraints, costs or temporal sequences.

## Search limits and resource boundaries

`closure` permits 1–16 domains, up to 18 background and 18 check tables, each at most 100,000 listed tuples, and at most 100,000 Cartesian vectors; `suite` at most 100 worlds and 18 checks; `cover` 1–12 factors, up to 18 admissibility tables, 100,000 Cartesian vectors, at most 2,000 admitted rows and 250,000 row/projection incidences. CLI input limited to 8 MB. `max_subsets` bounds subset enumeration separately per objective, 1–262,144. Enumeration above assignment/interaction caps returns `SEARCH_LIMIT` with no certificate. A limited exact subset search can return the complete offered set as a verified full-cover fallback, with `SEARCH_LIMIT` rather than `OPTIMAL`. `OPTIMAL` means minimum number over exactly the offered feasible choices with the encoded deterministic criteria, never global scientific or economic optimality. `UNCOVERED` has a concrete missing requirement under the supplied known evidence. All algorithms are bounded but larger allowed instances can still be expensive; prefer analytic reasoning when obvious.

The closure and suite modes do not infer arbitrary continuous values, correlate uncertainty automatically, estimate probabilities, validate real sensors, run a target application, or protect a user's secret benchmark by themselves. For state-changing/nonanticipative experimental plans use a corresponding model; a passed finite table is not an empirical calibration or causal comparison.
