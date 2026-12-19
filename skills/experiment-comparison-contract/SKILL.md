---
name: experiment-comparison-contract
description: 'Plain language: plan a fair head-to-head comparison of two methods, tools or prompts to see whether one really works better. Specify a defensible prospective comparison of methods, agents, prompts, tools, products or workflows when a user wants to determine whether an intervention made a difference. Separate opportunity and information exposure, task selection, treatment, raw outcomes, missing runs, negative transfer and uncertainty in a source-linked comparison contract. Use for general cross-domain comparative study design, not routine product recommendation, a single valid scientific proof, ordinary data quality work, or FSDP-specific causal claims already owned by fsdp-skill-evaluation. This Skill does not run the experiment. Ownership: prospective comparison design for methods or interventions; not designing a scientific experiment to reveal a mechanism.'
---

# Experiment Comparison Contract — v1.1 (2026-12-01)

## Owned result

Produce **a prospective comparability specification** that prevents hindsight redefinition and distinguishes what a comparison could establish from what it actually observed. A contract is not evidence of treatment advantage or a mandate to test all ideas.

## Inputs

Accept the decision-relevant intervention question, candidate treatments, strong incumbent baseline, task universe, accessible evidence and tools, relevant capabilities/opportunities, acceptable outcome dimensions, independence constraints, frozen protocols and user exclusions. When a live outcome already exists, mark it historical; do not pretend it was prospectively chosen.

## Procedure

1. **State one claim and stage.** Define whether the treatment affects question selection, candidate generation, verification, implementation, selection among existing outputs or downstream usefulness. Do not credit question selection for easier fixed-task solving.
2. **Fix genuine baselines.** A strong direct baseline may invent any treatment strategy given equal evidence, tool access, time or attempt opportunities. State what is matched, what differs by design, and whether both arms can actually run.
3. **Predeclare task sampling and outcomes.** Define task inclusion, assignment/order, qualitative and quantitative outcomes as appropriate, independent checks if possible, negative transfer, treatment contamination and decision rules before results. Keep originality, correctness, usefulness, diversity and preference separate; no invented weights or cost-centered FSDP scoring.
4. **Define raw evidence handling.** Preserve complete prompts/versions, source snapshots, tool opportunities, output pools, selection process and rejected/failed cases. Distinguish `NOT_RUN`, `INTERRUPTED`, `INVALID`, `MISSING`, `TIE`, `WIN` and `LOSS`; missing never counts as zero gain or a tie. Predeclare the planned denominator and the admissible range of unresolved outcomes if full-cohort identification bounds are needed. Do not change to a complete-case target after seeing the results.
5. **Address confounds.** Label shared datasets/oracles, nonisolated contexts, evaluator exposure, unequal search opportunity, changed information and effects preceding interventions. A neutral control is optional when it answers a real confound; repeated same-model judges do not create independence.
6. **Limit the permitted conclusion.** Specify what statistical or case-by-case observations would support, what remains unidentifiable and when the contract must be versioned rather than silently changed. Do not run, score or modify a frozen or excluded study through this Skill.

## Output contract

Produce a compact contract: `question`, `baseline`, `treatment`, `same_information_and_opportunity`, `task_frame`, `prospective_outcomes`, `negative_transfer`, `raw_evidence`, `missing_run_rules`, `confounds`, `decision_scope`, `not_run_status`. Read [comparison contract fields](references/comparison-fields.md) for multi-arm or long-horizon studies. For joint/pairwise judges, changing candidate pools or interactive critique, use its evaluator-frame and information-schedule section when those exposures can affect the comparison.

## Routing boundaries

`fsdp-skill-evaluation` owns FSDP Skill advantage and protected comparisons; the Data analytical owner handles business metrics and observed statistics; `independent-scientific-advisor-reviewer` owns claim-level scientific review. Do not make every scientific invention contingent on a controlled method trial or mistake a structurally checked protocol for an observed improvement.
