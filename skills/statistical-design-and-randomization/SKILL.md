---
name: statistical-design-and-randomization
description: 'Plain language: design a randomized trial or A/B test whose results support valid statistical conclusions. Construct statistically valid experimental inference from the actual assignment, sampling or comparison mechanism. Use for randomized or blocked designs, finite randomization tests, assignment-aware null distributions, exact inversion of sharp-effect tests, treatment contrast and uncertainty under restricted allocation, and statistical design-resolution limitations. Distinguish sharp nulls, population effects, finite-sample coverage, statistical power and causal/field interpretation. Not routine descriptive statistics, Bayesian posterior construction, predictive calibration alone, or a causal identification claim from observational association.'
---
# Statistical Design & Randomization v1.1-local

Start from the scientific estimand and actual design. Construct an inference procedure that matches the way observations or treatments became available; do not choose a test because it has a familiar name.

## Bind the assignment and observation law

Identify independent/randomized units, repeated observations, blocks, clusters, treatment assignment restrictions, outcome/measurement timing, missingness, interference, eligibility and analysis selection. Distinguish the randomization distribution of a fixed finite population from a sampling distribution over populations. If the actual assignment law is unknown, do not assume all label permutations are equally likely. Preserve coupled assignments within blocks or matched pairs; randomizing observations instead of assigned units invalidates the experiment. For observational causal effects use a separate identification argument.

## Construct the test and its uncertainty

- Specify the sharp null or other model sufficiently to impute the missing outcomes under every allowed assignment. Under a sharp constant additive effect tau, transform observed outcomes to `y0=y-tau*z_observed`, then enumerate permitted assignments and the predeclared statistic on y0. Exact two-sided p-value counts `|T(z)|>=|T(z_obs)|`, retaining ties. A sharp null test is not automatically a test for zero average effect under heterogeneous effects.
- Use the actual blocked assignment counts and declared uniform complete randomization, or explicitly model a different lawful probability on assignments. Derive the statistic's target, weights, and choice of direction before seeing outcomes. Report resolution (minimum attainable p may exceed alpha), not just a rejection flag. For finite small studies check enumeration; for large studies use a justified approximation/Monte Carlo procedure and characterize its additional uncertainty. Do not invent precision from repeated resampling.
- Invert the exact test to construct an effect confidence **set**, not necessarily a single interval. Preserve open/closed endpoints, unbounded components, ties and discreteness. With additive-effect imputation and a fixed linear contrast, the test statistic is affine in tau for each assignment; partition the entire real line at equality of absolute contrasts. Test boundary points separately. No grid alone certifies exact inversion. Coverage under the assignment law is not a claim of heterogeneous-effect coverage or a posterior probability for an individual.
- Choose sample allocation, blocking, pre-treatment covariates and measurements based on the target and real design constraints. Compare precision/power under plausible alternatives; exact type-I control is not useful detection power by itself. Preserve pre-specified analysis and outcome choices. For multiple hypotheses, adaptive stopping, missing outcomes or data-dependent test choice, use a separately justified error-control or sensitivity method rather than silently reusing single-test guarantees.

## Executable operation

Read [finite randomization contract](references/randomization-contract.md). Run `python -B scripts/randomization.py examples/blocked.json` or `examples/invert.json`. The standard-library helper handles 2..30 units partitioned into blocks with fixed observed treated counts, equal probability on the admitted assignments, size-weighted within-block difference in means, and a two-sided sharp constant additive effect test. Enumerates at most 4096 assignments for testing and 512 for exact real-line inversion. `examples/low-resolution.json` gives an unbounded confidence set. It does not infer the design, support arbitrary cluster/interference models, estimate heterogeneous effects, or claim clinical/field performance.

Use Scientific Experiment Architect for constructing experiments, Causal Effect Identification for structural identification, Bayesian Model Construction for posterior models, Uncertainty Calibration for predictive/decision risk and sequential coverage, and Scientific Evidence Synthesis for cross-study conclusions. Return actual statistic, admitted randomization law, effect or null, p-value/confidence set, assumptions and a discriminating next design change when relevant.

## Optional heterogeneous binary finite-design confidence region

For a fixed small finite population with binary potential outcomes, an independently justified explicit weighted assignment law, and possibly missing factual outcomes, use [binary schedule confidence](references/binary-schedule-confidence.md). Optionally run `python -B scripts/binary_schedules.py examples/binary-schedules.json`. Maximize exact sharp-schedule weighted p-values over every factual-compatible schedule; invert on the joint stratum effect-total vector, retaining discrete gaps, witnesses and the fixed denominator. No homogeneous-effect assumption or missing-at-random claim is required within this contract; no inference of the assignment law from data. Preserve actual scope, risk and design/record identity when transferring to evidence synthesis. Use the existing helper for continuous constant-additive effects.

## Composes with

Consume the causal target from `causal-effect-identification`; hand enrollment/resource forecasts to `forecasting-and-coherent-scenarios` for coherence checking.
