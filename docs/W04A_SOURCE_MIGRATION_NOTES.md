# W04A.1 — Source-driven development: preservation and integration contrast

Decision: KEEP_NEWER exact v1.4-local, no artificial version bump. The backup and reader expose v1.1; the observed mount, the exact 18-file cumulative member, the v1.4 historical tree and the pinned seed entry agree. All six indexed source trees were checked at file level. Every historical resource path is present; older entrypoints are superseded by v1.4's scoped contract, runtime path, record migration and coupled atomic operations. See the per-owner source record. A containing archive is unavailable; its alternative package matches the owner tree, not the container identity.

## Consequential worked case

The public synthetic fixture uses actual local SQLite explicit SQL transactions and the unchanged Skill helpers. The declared legacy wire contract is string `key` and `team`; v2 introduces canonical IDs, revision, effect state and optional nullable note. `001` remains a string and missing note differs from null. Migrate schema/data/epoch in one transaction. An observer on a separate connection sees the intact old state until commit. A deliberate exception before commit leaves the original schema and rows intact on reopen.

After cutover, old-client writes use the exact v2 view tokens and the sender-pinned intent. Two individually permitted transfers swap A and B; a single transfer violates the complete count vector. A partial batch never appears as a committed state to the observer; injection after the first row update rolls back the batch. The valid atomic retry preserves new-only fields and independently protected APPLIED/UNCERTAIN rows. A hidden post-cutover note change invalidates both snapshot and stale legacy token despite identical legacy projection. Recovery binds the current snapshot, rejects an older export and retains the residual. No generic migration algorithm or additional theorem needed.

Contract sources: selected `references/version-contract-binding-w4g.md`, `references/mixed-version-migration.md`, `references/coupled-atomic-patches.md`; installed Python 3.13.5 and SQLite 3.46.1 were directly observed. The references point to Python 3.13 sqlite3 explicit transaction mode and SQLite transaction documentation. The fixture actually exercised `BEGIN IMMEDIATE`, commit, rollback and independent connection observations; no external documentation retrieval is claimed in this run. No actual browser or remote API path is claimed. This is not distributed atomicity, a process-crash/power-loss test, production permission, or evidence that the native dispatcher invokes v1.4.

Mechanical contrast: fix a spelling-only comment in an otherwise unchanged file. With no dependency, interface, behavioral or shared-state change, perform the direct edit and inspect the narrow diff; do not require a migration proof, separate specification, full planning or source search. This is a reasoned nontrigger, not an observed independent model trace.

## Reproduction

- `python3 -B -m unittest discover -s skills/source-driven-development/tests -v`: 80/80 local.
- `python3 -B -m unittest discover -s tests -p 'test_w04a_source_migration.py' -v`: 6/6 local after correcting fixture-only connection lifecycle error (initial run 5 pass, 1 error).
- Exact package closure and Skill validator passed. Full-repository checks require the actual Git checkout, not the partial handoff. Native installation and model performance remain unverified.
