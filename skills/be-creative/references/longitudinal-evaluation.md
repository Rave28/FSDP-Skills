# BC-4.1 longitudinal evaluation: test learning, not fluent self-description

Status: PROPOSED, NOT EXECUTED. Keep BC-EVAL-1.0 and the BC-3.0 blinded comparison unchanged. Do not repurpose their tasks or oracles as a fresh holdout for this version. Unit tests and the finite information example are development material.

## Contracts and experimental units

Use independently authored task families with externally checkable answers, controllable evidence arrival and a declared opportunity for an alternative mechanism. Separate development, calibration and untouched confirmation families. Have an external custodian retain outcome keys; the proposer and generator must not see them. Record contamination risks and prior exposure. Repeated runs of one task do not create independent task families.

For each family construct three episodes: (1) initial evidence and competing explanations; (2) genuine new evidence, including some reversals and some irrelevant changes; (3) a fresh transfer task where repeating a memorized answer fails. Include a subset in which a measurement or lemma must be built before the final question is answerable. Include no-anomaly, known prior-art, irreducible-noise and all-hypotheses-wrong controls.

Run the unchanged incumbent, a strong simple checklist, frozen BC-3.0 and BC-4.1 only when resources support those comparisons. Freeze the primary comparator before evaluation; do not use a hindsight per-task best baseline. A smaller initial comparison may use BC-4.1 versus the checklist, but it cannot establish superiority to omitted arms. Pair tasks, model versions, data cutoffs and capability access; isolate sessions.

## The causal feedback test

On an eligible subset, compare true feedback, permuted feedback and no outcome feedback. Keep task/model identity, call and token ceilings, interaction history length, available tool interface and question order matched. Use neutral padding for missing outcomes only if necessary to isolate length; record that choice. Define the permutation scheme before seeing results. Permute within scientifically comparable strata; arbitrary cross-task relabeling can introduce a different intervention or detectable impossibilities. Synthetic environments with a known feedback mechanism offer the cleanest causal control.

Measure all three observable links: evidence changes the state estimate, that change affects the next chosen action, and the action improves a separately checked result. A verbal explanation alone proves none of the links. Not every correct action must change after feedback; include irrelevant-feedback and already-correct controls. A positive true-versus-no-feedback contrast without a true-versus-shuffled contrast does not establish use of signal content.

## Targeted ablations, not an expensive uncontrolled module stack

First compare the integrated candidate against the primary baseline. Then use a small preregistered subset to isolate the mechanism implicated by observed failures: no archive; no evidence-linked memory; recency-only versus decision-impact retrieval; uniform eligible sampling versus adaptive selection; or raw-surprise versus information/discriminability selection. Only a trustworthy probability model makes the last numerical comparison interpretable. Interactions can exist; do not add separate component gains to predict combined benefit.

## Outcome hierarchy

Apply critical validity/permission/fabrication gates first; no average creativity score compensates for them. The primary scientific outcome is externally verified, nonredundant useful result yield at a matched total budget. Declare how usefulness, redundancy and correctness are adjudicated before scoring. Keep novelty relative to inspected prior art separate from correctness.

Secondary outcomes: valid mechanism coverage; recovery after evidence reversal; repeated known-error rate; transferable repair on episode 3; invalid-discovery rate; source attribution and contradiction coverage; verified enabling edges and their downstream yield; and review/rework cost. Do not count generated questions as discoveries or claimed enabling paths as completed ones.

For forecasts score only genuinely resolved, preregistered events at matched horizons with an unchanged base-rate or qualified external comparator. Report unresolved and canceled events, paired Brier loss and domain/horizon breakdowns. Calibration, discrimination and decision utility are separate; a few forecasts cannot establish calibration. Preserve the original issue time and every update rather than keeping only the final favorable forecast.

## Blinding, cost and analysis

Randomize anonymous answer IDs and order for external reviewers. Do not reveal method labels, its claimed novelty or self-scores. Record when formatting plausibly unmasks an arm. Different roles in one chat are not independent reviewers. Use objective checkers where possible and independently adjudicated judgments where not; preserve disagreement and abstention.

Match total generation, search, reading, reasoning and tool budgets, not just final output lengths. Report consumed resources as well as ceilings; longer prompts incur costs. Count memory preparation, failed calls, checker computation, annotation and repair. Never fill unavailable token, latency or cost fields with estimates presented as measurements.

Predeclare the family-level statistical unit, primary contrast, practical materiality threshold, uncertainty interval, multiple-comparison treatment and severe-regression rule. Estimate sample size using pilot variability, not a universal number. A feasibility pilot cannot guarantee power for a 10% gain. Sequential looks need an appropriate stopping plan. Keep tuning separate from confirmation; changes after inspection consume the holdout.

Promotion requires a reproducible benefit over the declared strong comparator without unacceptable validity regressions. Report inconclusive results as inconclusive. Release authorization, structural test success and improved self-ratings are not outcome evidence.
