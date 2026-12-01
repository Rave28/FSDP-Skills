# Scope-bound dependency lineage (v1.2)

Use this optional operation when agreement across several records may hide common ancestry or inferential dependencies. A single straightforward citation needs no graph. The helper is a finite audit of analyst-declared evidence, not an independent verifier, classifier of source text, statistical independence test, or proof engine.

## Model and minimal input

See `examples/lineage-case.json`. Run:

```sh
python -B scripts/lineage.py examples/lineage-case.json
python -B -m unittest discover -s tests -v
```

- `target`: exact `claim_id` and canonical scope description (population, assumptions, units, date/revision and status as applicable). The human/agent establishes meaning before encoding the exact binding. A matching string alone does not prove entailment.
- `nodes`: source records with unique `id`, `kind` (`original` or `derived`), `source` (`locator`, `revision`, `sha256` of inspected original bytes, or null when unavailable), `inspection` (`OPENED_ORIGINAL`, `OPENED_TEXT`, `REPORTED_ONLY`, `UNINSPECTED`), `parents`, `assumptions`, and explicit Boolean `dependencies_complete`. Use stable dependency IDs at the chosen granularity: for example `calibration:device-7:2026-11-02` or `oracle:checker-v3`. Do not set completeness true merely because no dependencies are mentioned. Original evidence records have `origin_id` (the established observation/run/source occurrence, not the report filename) or null if unresolved; derived records cannot mint another origin. `OPENED_ORIGINAL` means that this record's original bytes were opened, not that its upstream claims were reproduced. Missing parents remain visible. Parents are jointly relied-on dependencies; represent distinct alternative supports as separate candidates rather than unioning them into a single record.
- `candidates`: declared `node_id`, exact `target` binding and `relation` (`SUPPORTS`, `CONTRADICTS`, `CONTEXT_ONLY`). Preserve counterevidence. A report with a changed claim or evidence level does not inherit the original target merely because its wording is similar. Relations are assessed outside the helper; do not promote them from source assertions. Context-only, missing and mismatched candidates are excluded with reasons.

## Read the projection

For each candidate, propagate origin IDs, root content digests, assumption IDs and inspected ancestors through the selected dependency DAG. A missing origin, unavailable parent, derived record without parents, uninspected node or incomplete declaration prevents `complete=true`. Cycles on selected paths and malformed records are rejected. The limit is 512 nodes and 128 candidates; split large tasks only at a valid dependency boundary, and do not claim coverage beyond that slice.

Pair statuses are prioritized for readability, but retain every known overlap:

- `SHARED_ORIGIN`: the declared original occurrences overlap; copies and downstream reports do not count as new independent observations.
- `SHARED_ASSUMPTION`: known shared premise, calibration, simulator, data or oracle; distinct original occurrences may remain independent with respect to some other factors. The common premise is not thereby false.
- `IDENTICAL_BYTES_ORIGIN_UNRESOLVED`: root content digests match but distinct origin was declared. Byte equality cannot settle whether these are copies or distinct observations that happened to produce the same bytes.
- `SHARED_ANCESTRY_UNRESOLVED`: shared record but unresolved original identity.
- `UNRESOLVED`: no known overlap yet but at least one relevant lineage is incomplete.
- `DECLARED_DISJOINT`: no shared recorded origins, root digests, ancestry or assumptions in the complete declared slice. This is not authenticated or statistical independence. A missed latent dependency is still possible.

Use `relation_pair` and `support_only_disjoint_pairs` rather than counting a contradiction as corroboration. Never turn pairwise disjointness into an automatic claim verdict. Shared origin is not an equivalence relation over multi-parent candidates: A from X, B from X+Y and C from Y overlap along A-B-C, yet A and C can be disjoint. Do not collapse connected components into one root or assume all pairs across separate files are independent.

Use `assumption_consumers` and `origin_consumers` to identify known affected candidates when a premise is challenged or an origin is corrected. Unknown ancestry may hide other affected candidates. `lineage_sha256` binds a candidate and its selected dependency records; `projection_sha256` binds the requested candidate set and selected ancestry. The hashes are deterministic identity associations, not signatures, authenticity, an assertion of authority, or a test of semantic truth. When a relevant revision, relation, assumption or dependency changes, re-examine the affected candidate. Unrelated changes need not invalidate it. Do not preserve conclusions whose unrepresented premises changed. The checker does not execute a review or repair a premise; `shared-assumption-challenger` owns construction of a discriminator and the domain owner owns validity.

## Worked contrast

Two separate laboratory readings from different samples use the same calibration curve. Their origin IDs differ, but the common calibration is a shared dependency. A third report combines the two readings and cites both. It contributes another analysis, not a third measurement. If the calibration is challenged, all three affected candidates need review; a fourth independent method may remain useful. If two distinct studies use the same model assumption, do not claim their results are false; identify which claim remains conditional and design a comparison that changes the common premise. If a raw source cannot be opened, preserve the reported result and the exact missing locator rather than inventing an original or declaring independence.
