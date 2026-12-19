---
name: operational-state-reconciler
description: 'Plain language: reconcile conflicting project status reports and handoffs into one dated record of what is actually current. Reconcile two or more conflicting dated task, milestone, project, experiment, or authorization status records from handoffs, roadmaps, receipts, sources, or owner decisions. Produce a provenance-linked current-versus-historical status ledger, distinguish source authority and observation time, mark unresolved conflicts, and identify only the next permitted action. Use when status disagreements materially affect continuation. Do not trigger for a single unambiguous checkpoint, ordinary task execution, a general history summary, or domain release certification.'
---

# Operational State Reconciler

## Target and ownership

Determine **what operational state is supportable now** when dated records disagree. This is a cross-project *state conflict* tool, not retrieval, task execution, scientific verification, approval granting, release readiness certification or a replacement for project-specific authority. Protect older history and keep evidence of a completed scientific result distinct from authorization to take the next action.

## Input and source integrity

Accept at least two named versions/records that disagree, the target project and item, applicable current owner decisions, source authority order if defined, timestamps (recorded event vs publication vs receipt when known), and actual access. Open the consequential original bytes/text when accessible; label summaries `SUMMARY_ONLY`. An archive filename or an assistant's latest answer is not automatically the highest authority. If required originals are missing, state exactly which conflict cannot be resolved.

## Reconciliation workflow

1. **Normalize the item being tracked.** Give each milestone/action/experiment a stable `item_id`; preserve distinct identities for similarly named tasks and statuses from different branches. Record source locators, versions, event and record times, and whether each original was opened.
2. **Split different kinds of assertions.** Keep separate (a) current goal/priority, (b) activity status (`NOT_STARTED`, `IN_PROGRESS`, `DONE`, `BLOCKED`, `ON_HOLD`, `UNKNOWN`), (c) evidence of completion, (d) owner approval/permission, and (e) authority status. A later decision can change an authorized next action without independently reproducing a past scientific result.
3. **Apply the project's actual precedence.** Respect explicit owner and project authority constraints, sealed/frozen sources, executable current-tree truth where the project requires it, and applicable date/version conditions. Evidence from an unavailable upstream is provisional. Do not infer that newest file, largest package or most detailed summary automatically supersedes a primary source.
4. **Construct a conflict ledger.** For each discrepancy state which propositions differ, what source supports each, whether they can both be true at different times/branches, the controlling current record **within its actual authority**, and what remains unresolved. Distinguish `CURRENT_SUPPORTED`, `HISTORICAL_SUPERSEDED`, `BLOCKED_MISSING_ORIGINAL`, `UNRESOLVED_CONFLICT`, and `OWNER_DIRECTED_NOT_EXECUTED`.
5. **Choose a bounded continuation.** Report `CONTINUE`, `HOLD`, `RESTORE_SOURCE`, `ASK_SPECIFIC_AUTHORITY`, or `NO_OP`, with one next exact action in the permitted lane. A `DONE` report without an observed actual deliverable is `SOURCE_REPORTED_DONE`, not `VERIFIED_DONE`. Do not reopen a legitimately closed or frozen study absent an explicit new defect or owner request.
6. **Hand off without mutation.** Provide the reconciled status to `long-horizon-executor` or the appropriate domain owner if execution is requested. Preserve old records and rejected interpretations; do not silently edit native Projects, code, installation state, approvals or shared settings. Update a checkpoint only when authorized and actually writable.

## Output contract

Use a compact state ledger with `item_id`, `earlier_source_version_time`, `later_source_version_time`, `status_claims`, `originals_opened`, `authority_rule`, `resolution`, `current_supported_status`, `completion_evidence_level`, `authorization_scope`, `remaining_conflict`, `next_exact_step`. Explain which later decisions changed *routing* without automatically changing the evidence of previous experiments.

Read [worked ledger example](references/state-ledger-example.md) only if the dispute spans branches or more than one authority type; read [routing contrasts](references/routing-cases.md) when a domain or retrieval owner is in doubt.

## Direct-answer nontriggers and failure

- Resume one unambiguous saved task -> `context-continuity` (retrieval) or `long-horizon-executor` (execution).
- Audit whole-account source coverage -> `source-coverage-cartographer`; resolve support for a contested scientific claim -> `evidence-claim-lineage`.
- REFLEX source admission/UNIFIED vs LAB permissions -> `reflex-project-orchestrator` and `reflex-vintage-provenance-guard`; this general ledger is only a nonauthoritative adjunct if independently helpful.
- RaSeen repo evidence and release claims -> RaSeen current-tree specialists; this Skill never overrides same-tree source authority or makes readiness claims.
- FSDP frozen experiments and protected answer access remain under FSDP project controls. Historical closure records are preserved, not requalified.

**Characteristic failure:** An old package labels a milestone `NOT_STARTED`; a later owner decision labels it `ON_HOLD` after some work. Selecting the newest archive by filename or treating `ON_HOLD` as `DONE` loses the actual state. Preserve both timestamps, identify the controlling permitted action, and keep unverified work claims provisional.

## Optional revision-bound projection (v1.1)

For a conflict involving exact branch/revision, evidence available as of a decision, or independently required completion facts, read [revision-bound state projection](references/revision-bound-state-projection.md). Use `scripts/state_projection.py` on explicit source-qualified state-slot records. Separate recorded activity from the conjunction of observed completion criteria and from action prerequisites, including the required evidence kind for each prerequisite. Keep potentially controlling missing originals provisional, preserve ties and historical/out-of-scope identities, and never transfer a successful receipt to a different revision by task name. The checker is advisory; do not impose a synthetic precedence ranking or claim real authority or current execution from its output.

## Dynamic updates

A new authentic source, owner change, or contradictory execution receipt is a reason to revisit only the affected state rows. Record the changed precedence evidence and update the proposed next step; do not claim continuous surveillance or automatic owner-policy changes. Only hand off a versioned, evidence-labeled resolution.
