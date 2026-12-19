---
name: reversible-change-checkpoint
description: 'Plain language: plan a risky multi-file or multi-system change with a recorded baseline and a safe rollback path. Prepare a bounded change-and-rollback capsule before authorized related mutations across files, Skills, configs, documents, accounts or other dependent surfaces where one change may invalidate another. Capture exact baseline identities, impacted dependents, protected exclusions, rollback boundary, post-change observations and recovery actions without claiming that any mutation or restoration occurred. Use for coordinated cross-surface change planning, not a single disposable edit, routine git command, generic task execution, audit-only work or an automatic permission grant.'
---

# Reversible Change Checkpoint

## Distinct purpose

Record the **baseline and recovery boundary for a coordinated change** when multiple dependent surfaces may become inconsistent. It is a planning/checkpoint artifact, not a transaction engine or authority to write. Do not replace existing git, CI, project-specific or host rollback procedures.

## Inputs

Take the exact proposed change, target artifacts and accounts, current versions and available original bytes, downstream dependencies, user approval scope, protected exclusions, rollback capabilities, and the verification method belonging to each surface. A path in an archived handoff is not current filesystem authority. If baseline access is unavailable, mark `BASELINE_UNVERIFIED`.

## Procedure

1. **Set the mutation boundary.** List each read/write/action unit and existing authority; distinguish local reversible edits from publication, sending, destructive operations or externally irreversible effects. A go-ahead for one change does not approve adjacent changes.
2. **Pin recoverable baselines.** Capture actual current file IDs, revision numbers, hashes where bytes exist, original data location and expected format. Do not invent a backup or imply a remote system supports undo.
3. **Trace dependent surfaces.** Name which outputs, indexes, docs, references, models or settings may become stale. Distinguish *must update* from *review later*. Keep protected objects excluded from write scope.
4. **Plan bounded sequencing.** Prefer small independently reversible checkpoints; specify where a partial failure must stop. For truly irreversible operations, require the applicable host and project-specific approval and a mitigation plan rather than a fictional rollback.
5. **Define after-change evidence.** For each changed surface, specify an observable existence/semantic/integration check. Do not report a check as passed until actually executed. Respect the user's testing hold: a proposed test is not an executed one.
6. **Preserve a recovery route.** Identify the exact previous version/copy and the authorized restoring owner. If a rollback prerequisite is missing, mark `ROLLBACK_NOT_ESTABLISHED` and restrict claims. Do not auto-execute restoration or mutate protected branches.

## Output

Return a change checkpoint: `scope`, `baseline_and_source`, `dependent_surfaces`, `protected_exclusions`, `change_sequence`, `last_reversible_point`, `rollback_limit`, `verification_plan`, `observed_post_state`, `next_permitted_step`. Distinguish `PLANNED`, `BASELINE_PINNED`, `CHANGED_OBSERVED`, `VERIFIED` and `RECOVERY_UNRESOLVED`; these are scoped statuses rather than authorization.

## Boundaries

`git-workflow-and-versioning` owns repository version control; `long-horizon-executor` owns executing a multi-step task; `cross-artifact-consistency-auditor` checks completed related outputs; `artifact-delivery-integrity` checks final files. The project-specific executor and host own actual mutation. Do not claim a settings or Skill change was applied because a local copy was generated. See [checkpoint example](references/checkpoint-capsule.md) only for a multi-surface ambiguity.
