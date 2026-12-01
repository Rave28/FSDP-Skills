# Forecasting as a research instrument, not a novelty score

Use probabilistic forecasting only for well-defined, externally resolvable binary or multi-outcome events. Scientific conjectures, commercial wins, theorem validity and subjective "breakthrough likelihood" do not automatically support meaningful probabilities.

## Forecast card

For a binary event record: `id`, exact event, adjudicator/source, observable resolution rule, **issued_at before resolution_date**, probability `p`, reference `baseline_p`, plausible opposing reasons, update triggers, assumptions, and status `open` or `resolved`. Log the forecast before looking at the outcome. Keep open forecasts open rather than guessing the truth. Choose actual base rates where available; when not, use a declared naïve comparator such as 0.5 without calling it empirically calibrated.

For resolution Y in {0,1}, Brier score is `(p-Y)^2` (lower is better). Compare the same resolved questions at the same horizons against an unchanged forecaster or base-rate model. Use `python scripts/frontier_audit.py forecast-report --input forecasts.jsonl --out brier.json` for descriptive paired scores. The helper checks structure and chronology, not source truth, forecast calibration or statistical significance. Its `superiority_established` remains false regardless of scores.

Report sample count, unresolved/censored outcomes, score by horizon/domain, confidence intervals across independent event families when enough resolved events exist, and failure calibration. Calibrate by reliability diagrams or bin comparisons *only on adequate data*; never force fine calibration curves from 5 predictions. Check logical consistency (e.g., for disjoint exhaustive events, probabilities sum to 1, and `P(A and B)<=P(A)`). Coherence alone does not prove predictive skill.

## What to forecast within creative research

Useful predictions include: 'Will a published replication reverse this specific estimate by cutoff D?', 'Will the benchmarked method outperform the declared baseline on preregistered held-out conditions?', or 'Will a verifier produce a counterexample to the exact proposition by the scheduled review?' If a proof or computation is available now, **run it**; do not replace proof with forecasting. Never turn subjectively assigned typicality estimates in Verbalized Sampling into probabilities about external outcomes.

## Value-of-information planning

When explicit credible priors, outcomes, costs and utilities are available, compare experiments by expected posterior entropy reduction or decision-theoretic value of information. Without credible probabilities, use a **discriminability table**: experiment, outcome under leading model, outcome under null, measurement error, cost, stop rule. Prefer cheaper tests that separate models sharply. Label the choice as a heuristic, not a calibrated optimum.

## Anti-leakage rules

The resolution date alone does not establish that the fact was unknown at issue time: confirm data release/visibility if possible. Freeze task questions before running comparative methods. Do not retrospectively modify p, threshold or event criterion; append a new forecast version with original retained. Do not score model-generated futures as resolved observations.

## BC-4.1: selective prediction and temporal validation

Start with a documented base rate or a qualified external forecast, not a theatrical confidence estimate. Separate evidence sources by common origin; correlated reports do not supply independent likelihood ratios. Identify the most plausible contrary evidence and what would change the forecast. Use deterministic probability updates only with defensible inputs; an instruction to reason Bayesianly does not establish those inputs.

A learned pooling weight or recalibrator requires resolved training outcomes separated in time and task family from the evaluation events. Fit no calibration parameters on the same outcomes used for a performance claim. Until added value is measured, retain the external comparator and label model adjustments experimental; abstain from an adjustment rather than fabricate confidence. Do not infer statistically significant improvement from lower descriptive Brier scores on a few correlated events.

Freeze the event, threshold, cutoff, resolution source and missing/canceled-event policy before issuance. Preserve every forecast version and score the predeclared horizon, not whichever revision looks best. Show calibration, discrimination, accuracy and decision usefulness separately. Keep probability elicitation distinct from semantic typicality cues used during brainstorming.

