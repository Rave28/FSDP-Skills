---
name: authorization-scope-ledger
description: 'Plain language: track exactly what approvals and permissions were granted, amended, revoked or excluded before the next consequential workflow step. Reconcile the scope of multiple human approvals, amendments, revocations, subdelegations, and exclusions across a consequential multi-step workflow, especially when a later ''proceed'' might be confused with broad permission. Produce a source-linked authorization history and next-action boundary, preserving independent supports across partial revocations and binding reviews to the affected action and record revision. Use for repeated or conflicting approval records, not one ordinary request, native app permission settings, permission granting, or a general task-status ledger.'
---

# Authorization Scope Ledger - v1.1

## Function and strict nonauthority

Create an auditable **record of what a person approved, for what scope, and when**. This record is not a permission token or a delegation engine. Platform rules, native tool permissions, and project-specific authority remain controlling. Never infer approval by an alleged role, a stale handoff, the existence of a document, or this Skill's recommendation.

## Input

Take the named workflow, two or more consequential authorization events or a material changing approval, attributed human statements and their locators, actor/role where established, time, exact target/action/surface, conditions and exclusions, amendment or revocation information, relevant host account/workspace, and the next proposed action. Treat summaries as summaries, not independently authenticated original consent.

## Procedure

1. **Bind the action unit.** Name exactly what would be done, the resource/project/account, environment and scope. Different repos, branches, projects, connected apps, files and external recipients are different action units unless explicitly covered.
2. **Reconstruct approval events.** Record attributed source text, source version/date, who made the decision (or UNKNOWN), what action was allowed and disallowed, and any condition, expiration, revocation, delegation or later amendment. Distinguish user request, owner preference, formal grant in a project workflow, host permission and executed action.
3. **Do not widen ambiguity.** A phrase like "continue" refers to an actually established bounded next step, not open-ended authorization. Repeated past approval for task A does not authorize task B. A prior approval in one account is not transferable to a separate account.
4. **Reconcile multiple records.** Determine whether a later statement is a scoped amendment, explicit supersession, revocation, conditional permission, conflicting report, or unrelated task. Apply applicable project authority only to the matching action. If primary source or valid actor is unresolved, mark the exact uncertainty.
5. **Join scope to the *proposed* action.** Output `RECORDED_IN_SCOPE`, `EXPLICITLY_EXCLUDED`, `REVOKED_OR_EXPIRED`, `NO_MATCHING_RECORD`, or `UNRESOLVED`. Even `RECORDED_IN_SCOPE` means only that the evidence records apparent human approval; actual action must independently satisfy current platform, account, resource and tool permissions.
6. **Route next lawful step.** If authorization is missing or ambiguous, recommend the smallest specific confirmation or read-only preparation. If scope appears documented and the host permits, hand off to the actual action owner; never execute merely because the ledger exists. Do not edit approvals, access controls, repos, native Projects or external systems as part of ledger creation.
7. **Update conditionally.** Upon authentic amendment/revocation, append a dated event and reassess only affected action units and downstream dependencies. Retain old history. No background monitoring, automatic account synchronization, self-authorized scope extension, or automatic approval expiry claims without a recorded time rule.

## Selective scope projection for partial amendments

When several grants or parent-dependent delegations overlap, reconcile each exact action and its distinct supporting chains, not a whole-project approval flag. A named partial revocation removes only the stated scope of that grant and dependent chains under the actual applicable delegation semantics; independent support may survive. Distinguish revoking one support from a controlling explicit exclusion across supports. Never assume a renewed parent retroactively revives a revoked child. Preserve original records and unresolved interpretations.

For a finite, explicitly normalized history, consult [partial-scope projection](references/partial-scope-projection.md) and optionally run `python -B scripts/scope_projection.py PACKET.json`. Bind the external source review and condition observations to the exact action identity, subject, cutoff and relevant admitted record digest. A changed relevant scope or record requires reconsideration of that review, not automatically a fresh human approval; disjoint, unchanged actions retain their established scope. Unresolved or missing reviews remain unresolved. The helper cannot authenticate sources, grant authority, determine current host permissions, or execute actions. Use manual reconciliation for ambiguous order, competing authority, exceptions and unsupported delegation semantics. Use Tool Action Preflight separately when current execution readiness or ambiguous previous effects are material. Do not introduce this procedure into ordinary clear requests.

## Output

Produce a **source-linked scoped-authorization ledger** with `action_id`, `actor_and_authority_source`, `source_statement_locator`, `event_time`, `target_resource_account`, `allowed_actions`, `excluded_actions`, `conditions`, `delegation_limits`, `revocation_or_expiry`, `supersedes`, `record_confidence`, `action_match_status`, `host_permission_state`, `responsible_owner`, and `next_exact_step`. If no record establishes the scope, report no documented matching approval without implying that an action is categorically forbidden by law or platform.

Read [ledger format](references/ledger-format.md) for stable fields and [routing cases](references/routing-cases.md) when deciding whether a separate ledger is justified.

## Nontriggers

- Single unambiguous request to write or answer something: reply directly, no ledger.
- Current native app access grant, OAuth scope, connector installation or workspace configuration: use the host's actual permission mechanism.
- Conflicting task progress/done statuses without authorization dispute: use `operational-state-reconciler`.
- Domain-specific PR approvals or project release authority: the named project specialist controls the decision; this Skill may provide an optional, nonauthoritative history **only** when several permission events genuinely require reconciliation.

## Failure and safety boundary

An older note grants approval for one bounded code review; a subsequent "proceed" is treated as approval to publish or change a different repository. Reject this inferred expansion, preserve both sources and report a narrowly scoped next action. A complete ledger cannot make an unauthorized action lawful. Never disclose secrets, infer human identity beyond source evidence, or present ledger status as a verified grant by the host.

## Composition

`long-horizon-executor` owns execution dependencies; `operational-state-reconciler` owns conflicting work states; `raseen-founder-lane-handoff` and other project specialists own their domain approval doctrine; native host actions own enforcement. `skill-library-governor` owns changes to this Skill, not the approvals themselves. No mandatory chain or repeated authorization bureaucracy for simple, already-scoped work.
