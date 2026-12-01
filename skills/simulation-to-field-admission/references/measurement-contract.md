# Simulation-to-field measurement admission contract

Use this reference when a simulator's output is being converted into a testable real-world claim. The contract describes evidence requirements; it does not itself grant operational access or certify field readiness.

| Anchor | Required mapping |
| --- | --- |
| Scientific target | Physical quantity or decision and its scope, units, population and horizon |
| Simulated observable | Output variable, measurement operator, discretization and assumed precision |
| Field observable | Actual sensor type/channel, reference instrument, spatial placement, timing and units |
| Ground truth | Independently justified target reference, quality, alignment, missingness and possible shared bias |
| Calibration | Gain, offset, nonlinearity, drift, temperature/pressure dependence or other applicable factors |
| Disturbances | Noise distribution/bounds, correlated nuisance, unobserved regimes, confounders and site selection |
| Feasibility | Allowed physical states, accessible conditions, operator/safety restrictions, instrument availability |
| Inference | Exact identifiability, stability, uncertainty coverage, model discrepancy and threshold semantics |
| Protocol | Preregistered comparisons when suitable, baseline/null, intervention/control, holdout, sample/time plan |
| Evidence | Originals opened, actual field observations, code/results actually run, and remaining unknowns |
| Claim | Strongest wording supported now and what additional data would change it |

## Distinguish types of success

- A proof of `injective(h)` in a noiseless model is an exact mathematical result.
- A low-loss estimator on synthetic data tests a generator and implementation under the generator's assumptions.
- A calibration curve on a bench tests that instrument under those conditions.
- A blinded, temporally appropriate field comparison can support a scoped prediction claim, with uncertainty and sample limits.
- Generalization to untested sites, seasons or operating regimes remains an inference requiring support, not a direct observation.
- Deployment safety, security or legal compliance is outside this scientific contract.

Never treat a simulator trained and tested against its own deterministic generator as independent external evidence. Do not create real field data by adding synthetic noise to synthetic observations. Preserve identity of reference instruments and provenance of each observation.
