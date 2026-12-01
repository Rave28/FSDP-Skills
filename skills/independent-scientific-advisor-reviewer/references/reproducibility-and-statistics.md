# Reproducibility, numerical verification and inference

## Vocabulary (do not collapse)
- **Analytic proof**: logically valid theorem under explicit assumptions.
- **Symbolic verification**: algebra checked for a specific expression/representation, not analytic existence or generality.
- **Computational reproduction**: same supplied code and data yield consistent numerical outputs; does not test independent assumptions.
- **Independent numerical implementation**: fresh implementation of the same mathematical target, subject to numerical limitations.
- **Replicability**: new independently acquired observations/study data supporting a similar claim; not just new random seeds of the same simulator.
- **Empirical validation**: match to real-world observations with appropriate uncertainty, selection and comparison controls.

## Simulation check protocol
1. Record source revision/hash, command, environment, versions, hardware if material, random seeds, number of trials, inclusion/exclusion rules, and raw outputs.
2. Verify a hand-computable tiny case, a known baseline, an analytical invariant, a deliberately pathological case, and boundary behavior.
3. Change independent factors (mesh resolution, tolerance, timestep, regularization, initial conditions, boundary values) to test sensitivity; report whether runs converge.
4. Independently recompute reference targets. Avoid using the simulator's own output as the sole "ground truth".
5. Distinguish exact equations from approximations, point-source divergences, hidden cutoffs and floating-point cancellation.
6. Separate in-sample tuning, exploratory searches, frozen model parameters, held-out tests and truly independent data.

## Statistical certification protocol
1. Identify estimand (parameter, witness, detection power), null hypothesis and rejection/certification event.
2. Specify measurements and allowed adaptation, stationary-state assumption, independence, calibration and any shared-sample correlation.
3. Derive a confidence bound with the correct inequality direction and applicable constants. For non-i.i.d., adaptive or dependent observations, do not borrow an i.i.d. bound without proof.
4. Control selection and multiple comparisons; if estimator/hyperparameters are selected on evaluation data, include selection in the error budget or test on held-out data.
5. State **coverage/false certification** and **power/false negatives** separately. Confidence is not power. Zero observed failures produces a binomial upper bound, not zero risk.
6. Check worst-case null/boundary states: rank-deficient, product, classical correlated, noise endpoints, and adversarial orientations; do not use only maximally mixed controls.
7. Compare the best credible baseline solving the **same** task at the same error guarantee, measurement budget, calibration allowance and hardware assumptions.
8. If sample complexity is claimed, separate fixed-budget experimental power from mathematically proved asymptotic or minimax rate; watch cross-terms that change O(1/n) into O(1/sqrt(n)).

## Quantitative sanity examples
- For a signed entropy combination, monotonic bounds on each individual entropy do not determine the sign of total error unless positive and negative terms are bounded oppositely.
- For Bernoulli p with n independent trials, zero failures implies a one-sided 95% upper bound near 3/n for moderate n; do not report "0% risk".
- A bound calibrated at alpha=0.01 controls the conditional false-certificate event only if assumptions hold; it does not establish that 99% of actual entangled states are certified.
- A local optimizer that found c is a lower bound on the global maximum; a convex/relaxed upper bound does not prove c is optimal unless bounds coincide.
- A finite-shot local-unitary-equivariant **population mapping** does not imply rotationally invariant sampling noise for fixed Pauli axes.

## Research artifact manifest
Record claim ID -> exact proposition -> assumption list -> source file/line/equation -> derivation or test command -> expected outcome -> actual outcome -> evidence label -> independent controls -> version/status -> remaining proof obligation.
For data, record findability, access conditions, formats, provenance and reusability where feasible (FAIR). Separate data and code publication permissions from scientific logic.
