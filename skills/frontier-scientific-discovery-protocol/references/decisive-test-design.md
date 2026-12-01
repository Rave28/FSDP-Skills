# Decisive test design for frontier research

## Choose an informative proof, observation or experiment
A test is decisive only relative to a **stated set of competing hypotheses**. When designing a test, specify the relevant items below. A valid theoretical construction need not have an immediate empirical discriminator.
- H1 (mechanism): exact prediction, parameters and boundary conditions.
- H0 (null/established alternative): exact competing prediction.
- Discriminator D: value/state/outcome where H1 and H0 disagree.
- Feasibility and evidence limits: proof prerequisites, available toolchain, data, hardware, intervention permissions and numerical errors. Do not turn expense into a scientific-value score or stop rule.
- Rejection criterion: observable/sign/range/equality that falsifies H1 under its own assumptions.
- Artifact: code, lemma proof, formal certificate, raw observations, or control data required.

## Mathematical theorem test
1. Formal statement with forall/exists qualifiers; identify hypotheses borrowed from other theorems.
2. Build simplest legitimate counterexample (rank 1, n=2, zero coupling, boundary case).
3. Independently derive critical algebra; symbolic manipulation may check equations but not unstated regularity.
4. If numerically suggested, attempt analytic rational/certified expression and provide error bounds; test condition number, singularities, and limits.
5. For computational proof, log theorem prover/solver, version, exact model, proof object/certificate and all assumptions; finite random tests never suffice for universal quantification.

## Mechanism or physical test
1. Derive action-to-EOM-to-observable chain; a fit with flexible parameters is not a prediction of the underlying mechanism.
2. Check energy, symmetry, causality and EFT validity where they determine the mechanism's admissibility.
3. Compare with strongest ordinary explanation; compute discriminating predictions under held-out or counterfactual conditions.
4. Use a genuinely distinct numerical method and grid/step convergence when they address a material error; do not claim independence merely from different code. For confirmatory claims, fix holdout and analysis before seeing its results.
5. Where possible, define a perturbation or intervention that changes the proposed causal mechanism but not the null.

## Statistical benchmark test
1. Predeclare estimator, selection, null, confidence error alpha and minimum relevant effect size.
2. Record training/evaluation split, independent seeds, data preprocessing, state equivalence and paired controls.
3. Choose a validity proof for confidence bounds; do not substitute 100 simulation successes for confidence coverage.
4. Report two separate axes: false-certificate control and power vs budget. Count calibration shots and allowed measurement reconfiguration.
5. Compare against a serious baseline with equivalent output (entanglement only vs coherent information) and against the strongest known bound permitted by the data.
6. Retain failed candidates and exact rejection criteria; do not tune anew on final holdout outcomes.

## Availability and scope
If a relevant test cannot run, retain it as NOT_RUN with its missing prerequisite, and continue other informative derivations or constructions. Do not invent a substitute trial. Preserve the distinction between correctness, novelty, usefulness and any effect of a research method.

## Red-team outcome classification
- **SURVIVES:** passes predeclared check in its stated domain; open assumptions remain named.
- **WEAKENED:** only narrower domain, different rate, or smaller effect remains.
- **FALSIFIED:** explicit counterexample or decisive data reject the claim under its own assumptions.
- **INCONCLUSIVE:** missing data, insufficient precision/power, ill-posed boundary, or computational limitation.

Negative results can be scientifically useful if their conditions, counterexample and proof are explicit.
