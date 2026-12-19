---
name: assumption-change-impact
description: 'Plain language: an assumption changed after work was done, so trace which conclusions and artifacts still hold, fail or need redoing. Analyze a material change to a premise, mathematical assumption, model definition, data schema, measurement convention, or technical constraint after dependent conclusions or artifacts have already been produced. Trace which results survive, require rederivation, fail under the new condition, or remain unresolved in a bounded dependency-impact graph. Do not trigger for a fresh problem, a routine typo, a single contested citation, or a generic task-status update.'
---

# Assumption Change Impact

## Owned outcome

Answer **what remains supported after a known premise changes**. Distinguish a result invalid under new assumptions from a result still valid under its original assumptions. Do not declare a whole research project or release invalid because one branch changed. The Skill traces dependencies; proof, measurement, code execution and deployment authority remain with their respective specialists.

## Inputs

Accept the original and revised assumption in exact language, effective version/time, the relevant dependent claims and artifacts, a source/dependency graph when available, and project-specific source authority. Mark original files actually opened versus source-reported summaries. For major results, recover the direct premise-to-conclusion chain rather than inferring it from shared vocabulary.

## Targeted procedure

1. **Pin the delta.** Express `A_old -> A_new` with scope, quantifiers, definitions, units, timing and any unchanged constraints. Identify whether the change is a stricter premise, weaker premise, alternate model, changed population or new measurement definition; these are not interchangeable.
2. **Trace actual dependencies.** For each affected theorem, simulation, forecast, decision, dataset, code path or report, identify the specific logical or data dependency on `A_old`. Record source locator/version and whether the edge was checked or inferred. Do not add edges from mere topical similarity.
3. **Classify branch outcomes.** Use `SURVIVES_IN_NEW_SCOPE`, `REQUIRES_REDERIVATION`, `COUNTEREXAMPLE_FOUND`, `ORIGINAL_SCOPE_ONLY`, `UNRESOLVED_SOURCE`, or `UNRELATED`. Preserve the difference between a new counterexample and an unanswered question; absence of a proof is not proof of falsity.
4. **Choose one consequential discriminator.** If feasible and warranted, give the smallest derivation, admissible counterexample, comparison or measured input that would resolve the highest-impact uncertainty. Under shared hidden variables retain dependence; one finite computational scan cannot certify a universal theorem.
5. **Route actual changes to owners.** Mathematical correctness -> scientific referee/proof checker; changes to external software -> development and tests; as-of source eligibility -> the domain vintage authority. This Skill does not mutate code, reapprove a policy, change a protected study or grant release status.
6. **Deliver a scoped impact map.** State unchanged results, affected branches, explicit open conditions, what the new model can and cannot claim, and one exact next useful action. Keep prior claims archived with their original scope.

Read [worked premise map](references/premise-change-example.md) when the change has several different kinds of downstream outputs. Read [routing contrasts](references/routing-cases.md) if a specialist already owns the task.

## Output contract

Return columns `affected_id`, `result_or_artifact`, `old_premise`, `new_premise`, `dependency_locator`, `edge_evidence`, `impact_class`, `necessary_new_check`, and `next_owner`. Include the evidence status `OPENED_SOURCE`, `SOURCE_REPORTED`, or `INFERRED` per relevant link; label **no observed rerun** if one was not performed.

## Key nontriggers

- A new scientific question with no inherited claims: answer it directly or use a science specialist.
- Two disagreeing dated task statuses: `operational-state-reconciler`.
- A single disputed claim across conflicting sources: `evidence-claim-lineage`.
- Tracking unresolved knowledge across many decisions without a specified premise change: `epistemic-debt-tracker`.

**Failure example:** A simulated sensor proof assumes independent bounded errors; later a shared-calibration error is admitted. The original conditional proof is not retroactively false, but its transfer to the new noise class is `REQUIRES_REDERIVATION`, not `SURVIVES` by default. A new counterexample within the new model is positive evidence for a boundary, not an invalidation of the original model's result.
