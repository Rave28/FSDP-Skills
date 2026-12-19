---
name: epistemic-debt-tracker
description: 'Plain language: keep track of important unanswered questions and missing evidence that could change decisions later in a long project. Track consequential unresolved knowledge across an ongoing multi-stage project when missing evidence, uncertain premises, or source gaps affect several downstream decisions. Produce a decision-linked unknowns register with evidence status, affected branches, revisit signals and possible discriminators. Use for accumulated epistemic dependencies that ordinary task tracking obscures. Do not trigger for a single directly answerable question, a basic to-do list, routine speculation, a source-coverage inventory, or one contested claim already owned by a claim-provenance specialist.'
---

# Epistemic Debt Tracker

## Distinct function

Preserve the *decision effect of uncertainty* over time without turning an open intellectual question into a failed milestone. Do not describe every unknown as debt. A missing fact is material only if its resolution could change an admissible decision, conclusion, priority or valid branch.

## Input contract

Accept a bounded project objective, candidate unknowns with source/version/date, actual evidence status, decisions that may consume them, stated owner priorities and applicable project restrictions. Treat inaccessible files or recalled results as `SOURCE_REPORTED`, not as directly inspected.

## Procedure

1. **Anchor the live objective.** Identify the decisions or conclusions whose support matters. If there is a direct answer, give it and stop rather than fabricating an unknowns register.
2. **Type each uncertainty.** Distinguish epistemic unknown, stochastic variation, unresolved user preference, pending implementation, unavailable original, and authorization/permission gap. Only genuine knowledge dependencies belong in the epistemic register; route the others to existing owners.
3. **Bind evidence and dependencies.** Record the exact open proposition, source locator/version, what is currently known, competing alternatives, and which decisions or conclusions depend on it. Preserve causal/temporal direction, not just shared keywords.
4. **Determine decision sensitivity.** Ask whether plausible admissible resolutions would change the target action, strength of claim or feasible branch. If all resolutions leave the decision invariant, mark `NON_BLOCKING_FOR_THIS_DECISION` while preserving research interest. Do not treat a source gap as proof of failure or a missing experiment as a negative result.
5. **Identify a useful discriminator.** Recommend the smallest lawful source recovery, calculation, observation, derivation or confirmation likely to resolve a consequential fork. A proposed experiment is not observed evidence; do not require cheap experiments for fundamental science.
6. **Preserve independent progress.** List any unaffected branches that can proceed now. Do not reopen frozen studies, bypass project permission, force an approval process, or replace a strong direct answer with administrative status work.
7. **Update on real events only.** Revisit affected entries when a new primary source, decision, definition change or contradiction is supplied or observed. Preserve prior entry status and the event that changed it. No background polling, silent account sync or automatic Skill editing.

## Output contract

Produce a compact decision-linked unknowns register using [register format](references/unknown-register-contract.md). At minimum: `unknown_id`, `exact_unknown`, `kind`, `evidence_locator_version`, `evidence_level`, `dependent_decision`, `decision_sensitivity`, `resolution_status`, `next_discriminator`, `nonblocking_branch`, `revisit_trigger`, and `owner`. End with one useful next action *only if* the objective still requires one.

Status vocabulary: `UNRESOLVED_MATERIAL`, `SOURCE_MISSING`, `CONDITIONAL`, `NON_BLOCKING_FOR_THIS_DECISION`, `RESOLVED_IN_SCOPE`, `AUTHORITY_BOUNDARY`, `UNKNOWN_DEPENDENCY`. Each status is relative to its named decision and evidence; none is a domain certification.

## Worked failure boundary

An economic benchmark lacks authenticated dated observations, while a separate theoretical sensitivity result can proceed without them. Do not mark the whole project blocked or invent data; mark the benchmark dependency `SOURCE_MISSING` and the independent theoretical branch `NONBLOCKING`. If the missing source later appears, verify its identity and reassess only dependent decisions.

## Ownership and composition

`long-horizon-executor` owns completing the task and ordinary blocker routing; `operational-state-reconciler` owns contradictory dated state records; `evidence-claim-lineage` owns a particular contested source-backed claim; `source-coverage-cartographer` owns corpus coverage. This Skill owns **cross-decision epistemic dependencies only**. `reflex-vintage-provenance-guard`, RaSeen same-tree owners, and FSDP protected-study instructions retain their special authority. Refer to [routing contrasts](references/routing-cases.md) only when overlap is material.

Do not score scientific value by cost or tokens in FSDP. Do not imply that a more complete ledger establishes a creative-method advantage.
