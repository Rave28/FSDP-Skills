---
name: acceptance-evidence-trace
description: 'Plain language: check whether a big project deliverable or migration actually meets every acceptance criterion, with evidence for each requirement not just claims. Audit whether a substantial completed or in-progress multi-step deliverable, migration, research milestone, integration, or deployment preparation satisfies explicitly declared acceptance criteria. Build a source-linked requirement-to-observed-evidence matrix and identify missing, partial, contradicted, or merely reported outcomes. Do not trigger for ordinary task execution, brainstorming, a single routine answer, checking physical ZIP existence alone, judging Skill use procedure, or judging whether a proxy measures the user''s true goal.'
---

# Acceptance Evidence Trace

## Owned outcome

Answer **which declared acceptance conditions are actually supported** by the artifacts and actions observed. This is an evidence-binding audit, not a task manager, a physical-delivery checker, a scientific referee, a production certification or an authorization grant.

## Inputs and authority

Accept the dated user/sponsor acceptance contract, item or milestone identity, its version, allowed evidence sources, actual output artifact locations, relevant execution traces, and any project-specific acceptance authority. If a contract is ambiguous, label the criterion provisional rather than silently relaxing it. Source-reported tests and unobserved external actions must never be promoted to completed acceptance.

## Procedure

1. **Freeze the claimed criterion, not the project.** Extract material acceptance requirements and their dependency conditions from the applicable version. Distinguish `FILE_DELIVERED`, `EXECUTION_OBSERVED`, `RESULT_VALIDATED`, `EXTERNAL_OUTCOME`, and `HUMAN_DECISION` when the user distinguishes them. Do not invent new obligations.
2. **Map each criterion to evidence.** Name the exact test/run/receipt, file revision, check scope, result and source locator. Mark whether a source was opened, a check was performed in the current run, or it is historical/owner reported. A passed validator for one file is not evidence about another file or version.
3. **Evaluate coverage and contradictions.** Use `MET_OBSERVED`, `MET_REPORTED_LIMITED`, `PARTIAL`, `BLOCKED`, `CONTRADICTED`, or `NOT_OBSERVED`. Distinguish no evidence from evidence of failure. If a criterion requires independent field/customer/provider confirmation, local simulation remains `PARTIAL` or `NOT_OBSERVED` for that condition.
4. **Respect the owner and permission boundary.** A green matrix is not automatically an approval, certification, authorization to publish, production readiness or a policy exception. If a protected gate requires a named human or external owner, identify that dependency without simulating the decision.
5. **Suggest the smallest repair or gap resolution.** Provide a minimal targeted test/source recovery where that would establish the claimed acceptance, or classify an unavailable tool or approval as a blocker. Do not run unapproved external actions. Hand actual execution to `long-horizon-executor` or the domain specialist when requested.
6. **Report a bounded verdict.** State exactly which criteria are satisfied in scope, which remain unresolved, evidence level and one next lawful action. Do not collapse unrelated unmet gates into an overall PASS.

Read [acceptance matrix example](references/acceptance-matrix-example.md) when a delivered artifact and a remote action are being conflated. Read [routing contrasts](references/routing-cases.md) when an existing owner is a closer match.

## Output contract

Provide `criterion_id`, `source_contract_version`, `literal_or_normalized_criterion`, `required_evidence_type`, `observed_evidence_locator`, `evidence_time_and_scope`, `evidence_status`, `criterion_status`, `gap_or_counterevidence`, `next_owner_and_action`. End with `ACCEPTANCE_SUPPORTED_IN_SCOPE`, `PARTIAL`, or `UNRESOLVED`, including the denominator of criteria assessed. Avoid calling an absent receipt a failed execution.

## Routing

- Completing the actual work: `long-horizon-executor` / relevant domain executor.
- File/ZIP/link existence or physical integrity only: `artifact-delivery-integrity`.
- Checking scientific proof or empirical model: relevant scientific specialist.
- Auditing Skill selection, loading or adherence: `skillcoach`.
- Detecting inappropriate substitution of a KPI or milestone for the governing goal: `goal-proxy-drift-auditor`.
- RaSeen and REFLEX project-specific release/source authority remains with their project owners.

**Characteristic failure:** The user asked for a Skill installed and routed in the app. A valid packaged ZIP proves `PACKAGE_CREATED` but cannot satisfy `APP_INSTALLED` or `LIVE_ROUTING_OBSERVED` without actual host evidence. Mark those acceptance criteria unobserved, not passed.
