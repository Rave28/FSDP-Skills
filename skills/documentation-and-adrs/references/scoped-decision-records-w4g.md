# Scoped decision, source and rollback records

Use for a significant decision whose later reuse depends on version, effective time, authority, premises, alternatives or dependent surfaces. A concise paragraph can suffice; do not create a universal registry or replace ordinary engineering ADRs.

## Record the consequential distinctions

- Stable decision ID; original source locator, exact revision and date as available; record time versus decision/effective time. If a date or decision maker is unknown, mark it unknown.
- Requested outcome and affected system/project/version, protected exclusions, current assumptions/constraints and the evidence actually relied upon at decision time. Preserve rejected alternatives, rationale, trade-offs and conditions that might reopen them.
- Decision disposition (proposed, accepted within scope, rejected, superseded in specified scope, deprecated). Name the actual authority and source or mark authority unverified. Separately record implementation status (not attempted, attempted, observed changed, verified in scope, unresolved). These dimensions can differ. Do not create authority by documenting it.
- Consequential dependents: exact source/consumer property affected, not mere similarity; distinguish unchanged, review required, rederive or incompatible. Keep historical results under original premises; a new decision is not proof that a prior conditional result was false.
- Rollback: recoverable baseline identity and scope, prerequisites, owner, trigger, last reversible point and consequences that cannot be undone. A saved old configuration is not proof data written under a new schema can be restored. An actual coordinated cross-surface rollback plan belongs to `reversible-change-checkpoint` where needed; no automatic restore.

## Example: a version-specific migration

ADR-42 (illustrative): accepted to change one consumer from the v1 synchronous completion API to the v2 job-acceptance API in a staging environment only. The old response was evidence of completion; the new response is evidence only of acceptance. Keep the previous contract and dependent documentation. The new consumer must obtain terminal status through the authorized interface before reporting completion. Production is excluded. A local typecheck is not execution evidence. If the status endpoint is unavailable, implementation remains unresolved rather than "done". Rollback requires the prior compatible consumer and service contract; already accepted external jobs may still need reconciliation, so restoring a file does not undo them.

A scientific analogy: a proof under independent bounded noise stays valid under those assumptions even if a later model admits shared drift. Record the changed premise and which transfer claims need rederivation. Do not rewrite the original claim or acceptance criteria to match the later outcome.

## Compose only when needed

`authorization-scope-ledger` reconciles multiple conflicting permission events; `operational-state-reconciler` owns conflicting dated work-state records; `assumption-change-impact` traces consequences of changed premises; `as-of-evidence-eligibility` owns historical availability for decisions. Domain owners establish scientific truth, release approval and actual implementation. `documentation-and-adrs` records the bounded decision and its rationale; it does not require loading these Skills for ordinary ADRs. Use `human-writing-craft` for reader-focused expression when a distinct writing task warrants it. Never copy confidential sources or grant authority across projects merely by creating a portable record.
