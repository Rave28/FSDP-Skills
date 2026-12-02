# Worked cases and constructive research moves

## 1. A score is not a probability

A claim verifier labels every statement supported with confidence 1. Its weighted trust score can be 100 even when every reference claim is incorrect. A separate reference audit, not another self-rating, resolves this. Define truth relative to source entailment and external correctness separately. Calibration cannot repair a wrong target definition. If one answer contains 30 correlated claims, use the whole answer as the independent unit for an answer-level loss or justify a cluster-aware alternative. Do not count claims as iid replications by default.

## 2. Marginal coverage can hide the wrong subgroup

A hypothetical population with 90 common and 10 rare units has all common labels covered, all rare labels missed. Marginal coverage is 90%, rare coverage zero. A policy accepting only rare units has acceptance 10% and accepted error 100%, consistent with the marginal bound. Remedy: define a scientifically relevant regime partition before calibration/audit; collect adequate independent reference evidence in each, or return an explicitly unsupported regime. Do not find groups on the same audit then claim the predeclared guarantee for the discovery.

## 3. Retain decisions even with uncertain mechanisms

A monitoring task distinguishes three abstract states a,b,c. Both a,b permit action U, c permits V. If the predictive set is {a,b}, act on the invariant conclusion U rather than demand a singleton. If {b,c}, seek an observation separating the action classes; identifying a vs b is not necessary. A statistical predictive set only supplies the wrong-accept implication in the stated probability space. If all physically safe actions also depend on pressure or actuator feasibility absent from the labels, enlarge the target or use a robust policy construction instead. For a synthetic comparison of three fixed policies, see the development evidence accompanying the release: indiscriminate acceptance, singleton-only, and action-consensus. The sample is deliberately constructed, not independent field data.

## 4. The finite sample evidence frontier

With zero observed accepted errors, risk limit .05 and per-test error budget .01, the test requires at least 90 accepted independent units because .95^90<=.01 while .95^89>.01. With unknown accepted losses use the binomial tail at the worst-case error count. If a small audit fails, compute the missing evidence needed and the coverage denominator. Do not report 0% observed error as proven risk below 5%. A larger audit might still fail if true risk is too high; sample size is not the only cause.

## 5. Different uncertainties require different interventions

Suppose a leak and legitimate demand generate identical flow readings. Infinite calibration samples do not identify an individual leak from that observation. A new discriminator or justified physical constraint can resolve the collision. If a discriminator already exists but has only five independent reference outcomes, a new sensor is not automatically needed; collect representative truth and quantify the statistical bound. If operating conditions change so that the reference labels no longer measure the same quantity, neither increasing sample size nor score recalibration fixes the semantic problem. Restore the reference mechanism. This is a scientific design question, not a claim of sensor performance. For actual hydraulic use preserve the domain model and ground truth; never infer operational safety from the toy relation.

## 6. Preserve uncertainty dependencies

Two inferred values may share a calibration bias. Intersecting or combining their separately calibrated intervals can lose the shared variable or inflate confidence. Preserve the joint relation and calculate the actual decision contrast on the same world. If using two valid statistical sets with failure probabilities alpha1 and alpha2 in the same joint experiment, their simultaneous inclusion probability is at least 1-alpha1-alpha2 by union bound; do not assume independence or use the bound after unaccounted model selection. If one set is a deterministic sound bound, it can be intersected without consuming statistical error budget, provided the true state lies in it and domains agree. Empty intersection means conflict or model error, not vacuous success.

## 7. Use shift as a research parameter

At source risk 5% and coverage 80%, the joint-TV transfer theorem yields target risk <=10% at t=4%. To support an 8% target by the same bound, reduce justified t to 2.4%, improve source risk, or increase the justified source coverage. A feature-only drift report cannot supply that t. Investigate which underlying condition or target labels change. This creates a measurable research objective rather than a generic recommendation to be cautious. If support restrictions exclude some three-category transfers, exploit the sharper actual model rather than blindly using a worst-case envelope.
