---
name: uncertainty-calibration-abstention
description: 'Plain language: make predictions with honest uncertainty ranges and rules for when the system should abstain instead of answering. Construct and evaluate uncertainty representations, calibrated prediction sets, statistical risk controls and selective answer, abstention or information-acquisition rules. Use when a research or engineering task requires a justified error or coverage guarantee, probabilistic calibration, decision-specific uncertainty, distribution-shift robustness, or a constructive response to insufficient evidence. Distinguish empirical frequency, marginal prediction coverage, conditional accepted risk, confidence over audit samples, and deterministic model bounds. Do not trigger for routine expressions of uncertainty, ordinary fact lookup, generic risk lists, one-off probability calculation, a benchmark audit alone, or unsupported high-stakes individual assurance. Also use for anytime-valid testing and confidence sequences under adaptive stopping.'
---

# Uncertainty Calibration & Abstention Design — v1.1.1-local

Construct the strongest useful claim the evidence can support. Turn residual uncertainty into a precise unresolved distinction or an actionable research opportunity. Do not make abstention the default when direct reasoning or a qualified answer suffices. Use these operations selectively.

## Establish the uncertainty contract

Specify the target, offered population or compatible model class, prediction unit, actual information available at decision time, allowed decision/abstention/acquisition actions, loss or event, desired guarantee, and relevant horizon. Use the user's risk and coverage requirements; if absent, derive a frontier or conditional alternatives rather than invent acceptable risk. Preserve common latent variables and lineage. Distinguish:

- Self-reported confidence or verifier score; a useful ranking signal is not necessarily a probability. A score and its complement are not automatically correctness and error probabilities.
- Probability calibration (frequency among comparable forecasts); empirical bin agreement is not proof of conditional correctness. Use proper scores and independent evaluation when probabilities are requested.
- Prediction-set coverage over exchangeable calibration/test units, versus a population risk bound with confidence over an independent audit sample, versus a deterministic compatible-world guarantee.
- Uncertainty about the model or evidence itself, including unverified labels, unknown mechanisms and distribution shift. Do not hide these behind a narrow numerical interval.

Read [calibration contracts](references/calibration-contract.md) when choosing or deriving a statistical guarantee.

## Design a useful uncertainty representation

Use a direct exact bound or proof when available. Otherwise choose a probability, interval, disconnected set, plausible-world relation or prediction set appropriate to the target. Preserve correlations and incompatible branches; do not take a hull if its holes affect decisions. Nonempty evidence compatibility is required before claiming identification. Distinguish inner witnesses, exact sets and outer bounds. Do not attach a probability distribution to plausible alternatives without justification.

For split conformal prediction, freeze the score before calibration, use a suitable independent or exchangeable split at the actual sampling unit, and compute the finite-sample rank. Return the full set when the required rank exceeds the calibration sample size. Retain ties and unknown outcomes conservatively. Separate group-specific claims, calibration-sample conditional claims, marginal coverage and the coverage of one individual. Use the tool only within its stated model; do not tune on the calibration outcomes and then reuse the original guarantee.

## Calibrate the decision, not every latent detail

- Derive the decision or scientific conclusion supported by all states in a nonempty compatible or predictive set. A broad set can support one action when all elements agree on that action. For multiple possible actions, preserve the feasible intersection; if no common action exists, state the specific conflict.
- If a statistical set has marginal miscoverage at most alpha, an action guaranteed correct whenever the truth is in that set has marginal wrong-accept probability at most alpha. Conditional error among accepted decisions additionally depends on acceptance probability. Do not mistake marginal coverage for selective risk. See [decision and shift constructions](references/decision-and-shift.md).
- When statistical selective risk matters, build the policy and reference loss first, then audit offered units (including abstentions) under a fixed independent design. Jointly control risk among accepted units and coverage of offered units. Protect the full declared policy/group family from selection effects; unknown accepted losses must not disappear. A failed test is insufficient evidence, not proof that the policy violates its target. A passed test is not a release authorization.
- Use a justified shift model if transporting a guarantee. Feature-only agreement does not bound joint outcome shift. If support or exchangeability fails, bound the conclusion under actual assumptions, collect appropriate labels or report that the guarantee cannot be transported.

## Turn a failure of certainty into a constructive next move

Identify why the current guarantee is weak: irreducible observation collision; unmeasured model parameter; limited calibration/reference sample; missing truth; threshold or score geometry; subgroup heterogeneity; changed environment; or loss definition mismatch. These require different remedies. Do not treat all uncertainty as a reason for more data.

For action disagreement, exhibit two compatible states that require different actions, and design a lawful observation or intervention that separates those states before the decision. Prefer learning the decision-relevant distinction to full state reconstruction. For sparse reference evidence, derive the required calibration/audit count, not a new physical sensor. For subgroup failure, separate the changed regime and ask which mechanism or observations explain it. For unresolved shift, identify what bridge would justify a transfer; a score distribution alone cannot reveal changed label semantics. Preserve the useful conclusion already established and give a qualified answer while resolving only the consequential unknown. See [worked cases](references/worked-cases.md).

## Optional exact helper

Run `python scripts/calibration.py input.json` (or JSON via stdin) when a matching bounded representation is available. It supports `conformal` (rank and threshold, conservative score alternatives), `probability-audit` (finite-sample reliability/Brier bounds with unknown labels), `policy-audit` (simultaneous exact binomial risk/coverage tests), and `shift` (conditional total-variation transfer bound). Read [tool contract](references/tool-contract.md) before constructing input. The helper does not train a model, estimate distribution shift, infer scores/labels, enforce an independent split or validate the truth of input assumptions. Do not call it for a simple direct explanation.

## Deliver and compose

Return the actual target and decision, supported guarantee with probability space/model and assumptions, useful prediction or abstention, decisive residual ambiguity and smallest informative next action where needed. When using real data, record sampling unit, split, reference provenance, group definitions, counts, missingness, policy identity and evaluation conditions. Do not imply performance, medical certainty, safety, legal compliance, certification or production readiness from a toy calculation or statistical test.

Use `target-first-inference` for deterministic target ambiguity, `robust-intervention-designer` for policy/actuator synthesis under uncertain dynamics, `scientific-dataset-engineering` for sampling and reference truth construction, `scientific-experiment-architect` for discriminating preparations and interventions, `scenario-oracle-engineering` for adversarial test construction, or `benchmark-integrity-diagnosis` for a contested existing comparison only when that distinct subtask is needed. Preserve domain authority and the user's original objective. Do not require skill stacking or alter frozen research evaluations. [Source anchors](references/sources.md) document the evidence and derivations, not demonstrated Skill uplift.

## Sequential statistical evidence (v1.1)

When observations can influence stopping, experimental continuation or the next acquisition, distinguish fixed-sample error control from time-uniform guarantees. Use a prospectively specified nonnegative test supermartingale or confidence sequence under the actual filtration, null and sampling assumptions. Read [sequential inference](references/sequential-inference.md); `python -B scripts/sequential_inference.py examples/sequential_test.json` computes an exact rational mixture of predictable bounded-mean bets and an anytime-valid p-value process; the `confidence` mode returns conservative rational Bernoulli confidence-sequence endpoints. Do not maximize over retrospectively chosen bets, reuse fixed-sample p-values as anytime-valid evidence or infer causal validity from stopping validity. The helper is for one bounded conditional-mean stream or one constant-probability Bernoulli stream, not arbitrary adaptive multi-arm inference. Reject unsupported or mode-incompatible input fields instead of silently dropping a requested mixture, stopping or observation contract.
