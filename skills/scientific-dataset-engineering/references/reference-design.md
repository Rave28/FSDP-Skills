# Reference design and incomplete truth

## Match the reference to the scientific target

Declare the measurand, time interval, operating regime, intervention and required distinction before choosing a reference. Record raw evidence, acquisition and availability times, versioned method, uncertainty, calibration chain or proof premises, and applicability restrictions. When comparing two measurement channels, shared calibration or common preprocessing can couple their errors. An independently derived formula is not an independent physical measurement. A reference instrument can be traceable yet too imprecise for the task.

Reference types:

| Basis | What can be established | What not to infer |
|---|---|---|
| Exact mathematical construction | Target value under the stated model and checked derivation | Empirical or numerical truth outside the model |
| Controlled generation/intervention | Admitted known setting or resulting measured outcome | That intended setting was physically realized without verification |
| Calibrated measurement | Estimate/compatible set with justified uncertainty and scope | Exact physical value or suitability for every use |
| Independent adjudication | Label under an operational rubric, with disagreement retained | Ground truth merely from majority vote |
| Weak rule/teacher-model label | Training signal under stated assumptions | Independent evaluation truth or correctness by fluency |
| Unavailable/ambiguous | An explicitly unresolved reference | Negative outcome, zero value or excluded case by default |

### Threshold labels without fabricated certainty

If a reference constrains target z to [l,u] and the intended positive event is z>=T, label positive if l>=T, negative if u<T, otherwise retain {negative,positive}. With a confidence interval rather than a hard compatible set, its coverage assumptions must stay with the label; the interval does not give an absolute logical guarantee. Preserve the actual continuous reading and uncertainty as well as any label. Example at T=1: [1.1,1.3] positive, [0.6,0.9] negative, [0.8,1.2] ambiguous. Rounding to the threshold would introduce a different labeling rule.

### Weak supervision and staged verification

Allow cheap labels for training or candidate selection and expensive references for calibration/evaluation, but maintain separate evidence fields. Map label sources to underlying facts or sensors; correlated votes do not multiply independent evidence. Construct cases where weak rules disagree, where they agree for the same wrong reason, and where none is available. Sample an admitted reference subset including low confidence, disagreement and apparent easy cases. If the target is population risk, include a probability-based verification mechanism with known nonzero inclusion probabilities across the relevant support; a targeted challenge sample alone does not estimate population prevalence. Use design-based estimators only with their actual assumptions and denominators. Keep reference labels obtained under a particular action distinct from counterfactual outcomes under another.

### Selective reference failure

If only cases that trigger an alarm receive independent inspection, a no-alarm case is not verified negative. With N fixed cohort members, k verified positives and m unverified binary outcomes, prevalence is bounded by [k/N,(k+m)/N] if verified labels are correct and no further constraints apply. For a fixed classifier with e observed errors among verified cases, its error lies in [e/N,(e+m)/N] under the same unrestricted completion assumptions. These are finite cohort bounds, not population confidence intervals. With uncertainty in verified labels or coupled outcomes, compute compatible bounds using the actual joint model. An intervention may prevent the outcome; absence afterward cannot be labeled a false alarm without a valid causal target and evidence.

A productive design asks: which accessible reference observations would most shrink the uncertainty of the intended conclusion? A simple worst-case error bound can guide which strata deserve verification. Do not select only cases predicted positive or discard difficult references unless the narrowed estimand is explicit. Record every attempted measurement and its failure reason. Do not invent a more informative ground truth when resources are unavailable.

### Design two acquisition lanes when reference labels are expensive

Keep a probability-sampled lane for population quantities and a contrast-targeted lane for discovering failures, unless the user needs only one of those goals. In a fixed cohort, if reference inclusion indicator I_i has a known positive probability pi_i and the reference yields exact outcome y_i, then the estimator sum_i I_i*y_i/pi_i has expectation sum_i y_i by linearity; independence of inclusions is not needed for this expectation, but variance estimation requires the actual joint sampling design. Divide by known cohort size for a mean. With unequal scientific weights use the actual weighted target and known total weight. This is a standard design-based identity, not a correction for an unknown selection mechanism, biased references, missing-not-at-random after sampling, unobservable counterfactual outcomes, or zero inclusion probability. A purely targeted challenge lane may expose specific failures without providing an unbiased prevalence estimate; retain it separately. Avoid combining two samples without accounting for overlap and their sampling designs.

Example: 100 fixed units, 10 verified positives among 20 inspected, 80 unverified. Absent additional assumptions, the cohort prevalence can be anywhere from 10% to 90%, even if all inspections are flawless. A probability-based inspection plan spanning the whole cohort gives a different inferential opportunity; it does not magically make the current selected records representative. Plan protected verification before judging methods or changing thresholds.
