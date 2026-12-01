# Finite shared-premise challenge

Use the optional checker only after identifying a consequential common premise and a defensible finite set of rival worlds. The ordinary reasoning procedure remains primary for open-ended questions. This tool does not generate a physically admissible world from Boolean labels, validate a theorem, authenticate a source, or estimate model benefit.

Run `python -B scripts/challenger.py examples/calibration-worlds.json` from the Skill root. Supply JSON with:

- `claim_id`, `scope`, `asserted_target`: exact target equality and scope. Targets and observation values are JSON strings, integers, booleans or null; use declared exact units or encode rational values canonically as strings. Floats and implicit tolerance comparisons are excluded.
- `premise`: selected shared assumption; `required`: all original Boolean premises; `relaxable`: explicitly permitted hypothetical relaxations (not an execution authorization). Only the selected premise may be false in the widened model. Preserve the other required premises.
- `observed`: exact common observation dictionary. Each listed world has a unique `id`, a complete `premises` assignment, `observations` covering the observed fields, and `target`. Construct worlds from the actual model and separately justify their admissibility. A list need not be exhaustive; do not generalize absence of a witness beyond it.
- `checks`: at least two unique IDs, source locators and dependency `status` on the selected premise (`OBSERVED_SHARED`, `PLAUSIBLE_SHARED`, `INDEPENDENT_ON_THIS_EDGE`, `UNKNOWN`). These statuses are asserted evidence classifications, not automatically authenticated findings.
- `protocols`: unique IDs with `outcomes` mapping world IDs to nonempty finite lists of possible exact readings. Missing world outcomes are unknown. Supply only protocols feasible in the listed worlds; an offered joint protocol needs its own joint outcome sets, not assumed independence of marginal observations. No costs or artificial utility ranking are required.

## Read the result

`IN_SCOPE_COUNTEREXAMPLE` identifies a listed admissible original-world target different from the asserted value, conditional on the supplied world law. `NO_COUNTEREXAMPLE_IN_LISTED_WORLDS` is not a general proof; `NO_LISTED_BASELINE_WORLD` is not vacuous success. `ROBUSTNESS_BOUNDARY_WITNESS` pairs an original supporting world with a relaxed world having the same observed information and a different target. A boundary witness does not invalidate an original conditional theorem. It can coexist with an in-scope witness, which is a distinct finding.

For each offered measurement, compare outcome sets for *all* pairs of viable worlds with different targets. A disjoint pair is separated for every declared outcome; overlap gives a possible ambiguous outcome; missing information receives no separation credit. `separates_cross_scope` concerns only differing-target pairs across the original and relaxed domains, not all premise classifications. `identifies_target` requires separation of every differing-target pair, including within the relaxed domain. With no relevant pair the corresponding flag is null, not evidence of a useful new measurement. A protocol can distinguish the original and widened models while failing to identify the target within the widened model.

`case_sha256` binds the exact canonical JSON input (mapping keys sorted, list order retained); any changed claim, scope, world or protocol must be re-evaluated. A digest binds bytes/meaning as encoded, not source authority. Do not confuse `FINITE_MODEL_CHECK_ONLY` with an executed observation or independently replicated experiment.

## Worked distinction

For integer x in {3,4,5}, b in {0,1,2}, and y1=y2=x+b=5, the three matching worlds are (5,0),(4,1),(3,2). With b=0, x=5 is supported over this finite domain. Relaxing b=0 gives a robustness boundary. Repeating the original reading separates no pair. An exact indicator of b=0 separates the original world from both alternatives, but cannot distinguish x=4 from x=3. A direct independent measurement of b, if physically available with the specified outcome law, identifies x in the declared model. If error broadens its outcomes so they overlap, guaranteed separation can disappear.

The constructive next action is to seek an observation with a different nuisance dependence, not to add another solver with the same calibration. Do not require this checker or a second Skill for an already adequate direct answer.
