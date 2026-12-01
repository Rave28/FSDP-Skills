# Coupled slices and acceptance

Use when a seemingly independent decomposition may break an actual shared invariant, visibility boundary, or resource commitment. Not needed for a sufficient plan or routine mechanical edit.

1. Bind the consumer-facing contract and the revision of the components. Identify which intermediate states are externally visible, which changes can be staged, and which commit, flag, schema change or action makes them live. A test of an individual component is not proof of the shared invariant.
2. Distinguish build precedence, joint resource constraints, approval and activation obligations. Reserve a common deadline and capacity only once, including retry and rollback requirements. If assumptions are unresolved, keep the affected acceptance conditional; don't make unrelated tasks wait.
3. Retain independent build/test tasks and combine only the coupled publication unit. State entry conditions, joint validation, activation, abort, rollback and observable final acceptance. Use source-driven-development for concrete version-bound migration; spec-driven-development for a distinct stateful requirement audit; premortem for a genuine prospective failure question. Do not require all three to run.
4. If staging cannot remain hidden, use a compatible transition or defer the unsafe activation. Do not pass an intermediate state as complete simply because its own unit tests pass. Check recovery after a partial failure against the latest applicable state, not an old backup that would erase newer valid changes.

## Worked contrast

An old client must remain usable throughout a storage and adapter migration. Suppose the new storage representation and new adapter are compatible together but each alone would break the old client. Sequential live publication exposes an invalid intermediate state in either order. An allowed hidden staging area plus a single atomic activation can keep the old pair visible until the new compatible pair is ready, under that visibility model. Acceptance requires a check of both the old and new visible states, injected abort, and evidence that the actual cutover boundary prevents mixed observation. A plan is not an observed deployment.

If ten units of processing are available before a deadline, eight normal units and four required retry units cannot both complete. A two-unit reserve is useful only if actually available with compatible eligibility before its activation cutoff. Reprioritization alone does not create capacity. A separate ordinary typo edit requires neither a new spec nor this plan.
