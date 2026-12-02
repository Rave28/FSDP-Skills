# Exact reconstruction helper — input and output contract

Run only on a matching finite disjunctive difference-constraint model. The script uses the Python standard library and reads only the provided JSON file/stdin. It has no external connectors, model calls, media decoding, hidden source validation or probability estimates. Build the observation-to-constraint relation first; keep evidence locators and assumption IDs in the input basis fields or a linked ledger. An inaccessible source does not become admitted by being mentioned in JSON.

## Run

From the Skill directory:

    python -B scripts/reconstruct.py references/examples/camera_audio.json
    python -B scripts/reconstruct.py input.json --max-branches 256
    python -B scripts/reconstruct.py - < input.json

All differences mean **to minus from**. Use integers or exact rational/decimal strings (e.g. `"1/3"`, `"0.25"`), not JSON floating numbers, booleans, NaN or infinity. `null` on a lower/upper bound means that side is unbounded. Intervals are closed; represent half-open or strict conditions with a different solver or explicitly labeled sound relaxation, not by claiming these intervals are exact. Use one variable per actual state or shared nuisance quantity; same string means same real unknown throughout a branch. All variables in a coordinate dimension must have compatible units and a common normalized coordinate system. Separate dimensions even if units match but frames are not aligned. Differences across dimensions are rejected.

## Minimal input

```json
{
  "scope": "Synthetic example; the camera correction is constant.",
  "variables": {"Z":"time_s", "c":"time_s", "event":"time_s"},
  "origins": {"time_s":"Z"},
  "constraints": [
    {"id":"cal","from":"Z","to":"c","lower":1,"upper":2,"basis":"declared calibration premise"},
    {"id":"local","from":"c","to":"event","lower":10,"upper":10,"basis":"synthetic local acquisition timestamp"}
  ],
  "choice_groups": [],
  "forbidden": [],
  "queries": [{"id":"event_time","from":"Z","to":"event","observation_error":"1/2"}]
}
```

Required top-level fields: `scope` (nonempty statement of assumptions and coverage), `variables` (map from ID to coordinate-dimension ID), `origins` (map from each dimension ID to one variable in that dimension), `constraints`, `choice_groups`, `forbidden`, `queries`. Every constraint has globally unique `id`, `from`, `to`, `lower`, `upper`, `basis` (nonempty source/assumption anchor). `basis` is not checked against actual evidence. Do not add a missing bound as zero; omit the constraint entirely if both sides are unknown. Origin normalization fixes only a coordinate convention: absolute physical alignment requires actual anchoring observations.

A `choice_groups` item is `{"id":"match","basis":"why alternatives cover scope","options":[{"id":"A","constraints":[...]},{"id":"B","constraints":[...]}]}`. The solver selects exactly one option per group. Empty option constraints are permitted (e.g. unmatched), but the group must have at least one option. If no exactly-one premise is justified, encode the appropriate joint possibilities, including none/both, or leave the model incomplete. `forbidden` contains objects `{"id":"f1","choices":{"left":"A","right":"A"},"basis":"declared one-to-one assignment"}`; each rejects any branch matching **all** the listed choices. This is a finite conjunction exclusion, not a general-purpose logic language. Use distinct constraint IDs even across alternatives. `queries` has unique ID and from/to pair; optional `observation_error` is the nonnegative error radius for a *prospective* scalar reading of that difference. It affects discrimination only, not existing observations.

## Results

- `EXACT_MODEL_RESULT`: the complete declared choice product was checked. `coverage` includes raw, checked, forbidden, inconsistent, feasible counts. `branches` has status, chosen options, feasibility assignment (origin zero in each dimension), exact query interval and assignments attaining each finite endpoint. An unbounded endpoint has null witness; no finite extremum is claimed. Inconsistent branches have a directed negative cycle with source constraint IDs and side/weight. Forbidden branches have matching exclusion IDs. Every finite bound and feasible assignment is conditional on the submitted model.
- `queries[id].intervals` is a union of disjoint closed intervals, not a hull; `null` represents negative/positive infinity at the respective side. `signs` lists every possible sign of to-from. For time coordinates a positive-only set proves the from-event strictly precedes the to-event within the model. `identified` means one finite singleton. Do not combine separate query endpoint witnesses as though they are one feasible assignment.
- `discrimination[group]` provides each feasible option's true query projection and possible future reading intervals after expansion by the requested error radius. `DISJOINT` gives perfect option discrimination for a guaranteed reading in the stated scalar-error model. `OVERLAP` lists actual overlapping reading sets in that model. `ALREADY_RESOLVED` is a single feasible option, not a new observation gain. An error model known only to bound the true error gives sound outer sets but overlapping sets may not be attainable. If the reading is not actually taken, this is a design result only.
- `INCONSISTENT_MODEL`: all declared branches excluded or inconsistent. No target or feasible-option result is emitted; inspect the branch witnesses and assumptions. Never report vacuous proof or choose a source to blame automatically.
- `UNKNOWN_LIMIT`: the preflight choice/work cap is exceeded before enumeration, no target or option exclusion is emitted. This is not infeasibility. Default raw product limit 256 (explicit option up to 4096); additionally a conservative graph-work estimate is capped. Input limits: 40 variables, 16 queries/groups, 32 options/group, 1024 total constraints, 512 exclusions, bounded rational sizes and 2 million characters on CLI. These are operational limits, not scientific constraints or guarantees of elapsed time. Prefer direct proof or a specialized complete/outer-bounding solver for larger problems.
- `INVALID_INPUT`: parse, schema or file error; CLI exits nonzero. Duplicate JSON keys, nonfinite constants, unknown fields, unknown or mixed-dimension variables, empty groups, unknown exclusions, repeated IDs, inverted bounds and invalid error radii are rejected. A numerical/internal execution failure must not be interpreted as a model result.

## Proof and boundaries

The graph feasibility and endpoint proof is in [joint reconstruction](joint-reconstruction.md). Complete finite enumeration of explicitly declared branches gives exact unions under the assumptions; this is a standard disjunctive temporal-constraint construction. No completeness is claimed for real scenes, unenumerated correspondences, nonlinear calibration, probabilistic tracking, arbitrary shared error polytopes, continuous unknown clock rate or joint multivariate query images. Use a justified linear/nonlinear/physical model or a sound outer approximation when necessary. A high similarity score, a clock synchronization statistic or a media locator is not a verified basis for a hard bound.

The helper does not make a field or forensic determination, authenticate sources or assign personal identities. No external application or model comparison was executed in developing it. The finite local checks support its declared algorithmic scope only.
