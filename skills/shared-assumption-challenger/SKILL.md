---
name: shared-assumption-challenger
description: 'Plain language: check whether agreeing sources, reviewers, or tests are truly independent or secretly share the same assumption. Identify consequential shared assumptions behind apparently independent agreeing sources, reviewers, implementations, simulations or measurements, and design an admissible challenger that changes the disputed premise. Use when agreement is being treated as corroboration although checks may share an oracle, dataset, model, calibration, generator or unexamined premise, or when asked explicitly to test independence. Produce a dependency map and discriminating counterexample or intervention. Do not use for routine single calculations, generic scientific refereeing, ordinary citation tracing or automatic experimental revalidation.'
---

# Shared Assumption Challenger

## Owned result and strict activation

Produce a **shared-premise dependency map plus one informative challenger** when a consequential conclusion rests on agreement among supposedly independent checks. The distinctive operation is to change an assumption that the agreeing checks jointly preserve, while keeping the tested claim, domain and admissibility visible. Not every pair of agreeing checks needs a challenger.

Do not substitute this Skill for `independent-scientific-advisor-reviewer` (scientific validity), `evidence-claim-lineage` (source support/dependency), `fsdp-skill-evaluation` (causal method comparisons), or `security-and-hardening` (runtime trust). Use them separately only if a distinct specialist conclusion is required.

## Inputs and minimum evidence

Identify the exact claim and its scope; two or more allegedly corroborating checks or an explicit dependence challenge; actual evidence about their inputs, model, code, data, oracle, scoring, calibration and source lineage; the assumptions that cannot be changed under the original claim; and any relevant protected material or authorization boundaries. If originals are inaccessible, record only the reported claims and treat shared premises as hypotheses, not proven facts.

## Operation

1. **Preserve the baseline.** Restate the claim and why the available checks agree. Separate the verified in-model result from any extrapolation to a larger population, physical system or user outcome. A correct result within its original contract remains correct after a new robustness question is posed.
2. **Draw the dependency graph.** For each check, trace decisive dependencies only: source copying, dataset split, generator, target definition, measurement calibration, oracle, theorem assumption, code library, evaluation procedure, decision cutoff or shared evaluator. Mark `OBSERVED_SHARED`, `PLAUSIBLE_SHARED`, `INDEPENDENT_ON_THIS_EDGE`, or `UNKNOWN`. Distinguish an independent implementation from independent assumptions and independent observations.
3. **Select a consequential joint premise.** Ask which shared premise, if false or changed, could alter the user's actual conclusion. Prioritize effect on validity or decisions, not ease of criticism. Skip unimportant common dependencies.
4. **Construct one admissible challenger.** Change that premise minimally while respecting the original object's domain, decision rules, permitted observations and physical preparation. Examples: introduce a common calibration offset instead of independent sensor noise; supply a lawful alternative data-generating mechanism; check both implementations against a separate oracle; or present a counterexample within the claimed theorem domain. Use actual relevant tools if authorized and needed, otherwise leave the challenger as a specific proposed check.
5. **Classify the inference.** If the altered case **violates** an explicit original assumption, classify it as an extension/robustness boundary, not a refutation. If it obeys the assumptions but breaks the conclusion, identify a true counterexample subject to verification. If the challenger cannot be executed or prepared, state that limitation rather than invent an independent witness.
6. **Report the smallest useful outcome.** State what the agreement supports, what is nonindependent, what challenger would distinguish interpretations, and whether the result was executed or merely designed. Stop after the consequential distinction; do not launch a mandatory audit campaign.

Read [premise map and example](references/premise-map.md) for a model with common nuisance, and [routing contrasts](references/routing-cases.md) only for ambiguous Skill selection.

## Optional finite rival-world contrast

When a shared premise is consequential and explicit finite rival worlds can be constructed, read [finite challenger](references/finite-challenger.md). Use `scripts/challenger.py` to compare the original domain with a one-premise relaxation under the same observations. Preserve all other required assumptions; distinguish an in-scope counterexample from an out-of-scope robustness witness. Compare offered measurement outcome sets for every different-target pair, including pairs inside the relaxed domain. A test separating baseline from alternative need not recover the target; overlapping or missing outcomes do not prove separation. Bind the result to the exact case and retain the limits of the declared model. Use the script only where this finite contract fits; otherwise reason directly and use a domain-specific proof or experiment.

## Output contract

Provide a compact ledger with `claim`, `check_ids_and_sources`, `decisive_shared_premise`, `dependence_evidence`, `proposed_change`, `admissible_under_original_contract?`, `predictions_or_failure_condition`, `executed_or_designed`, `surviving_original_scope`, `unresolved_or_next_discriminator`.

End with one of `NO_CONSEQUENTIAL_SHARED_PREMISE_FOUND`, `CHALLENGE_DESIGNED`, `IN_SCOPE_COUNTEREXAMPLE_CHECKED`, or `INDEPENDENCE_UNRESOLVED`, explicitly limited to inspected material. Never label planned checks as executed and never infer general model improvement from agreement of checkers.

## Direct nontrigger

For a one-line arithmetic result with a direct computation, answer directly. For a single mathematical paper under review, use the scientific reviewer. For conflicting copies of one claim whose issue is provenance rather than an alternative premise, use `evidence-claim-lineage`. Do not force an extra challenger when the user's correct direct result already satisfies the task.

## Characteristic failure

Two independently coded sensor solvers agree using readings modeled as separately bounded errors and the same assumed zero shared calibration offset. A third code implementation under those exact assumptions adds no meaningful robustness evidence. Construct a possible common-bias case and describe whether it is a lawful instance of the original model or a wider model. Preserve the original limited guarantee if the new case lies outside its assumptions.

## Authority and evolution

This Skill cannot certify independent replication, access sealed evaluators, change frozen studies, run paid or external experiments without actual authorization, approve a project decision, or overwrite the source domain's validity rules. A later source revealing a shared dataset or calibration may update the dependency graph and challenger; preserve the former report and unaffected results. Only revise the Skill after an actual repeated routing/error pattern or a materially new capability need; no background monitoring or self-modification.
