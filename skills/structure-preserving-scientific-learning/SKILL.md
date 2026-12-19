---
name: structure-preserving-scientific-learning
description: 'Plain language: fit a machine-learning model to scientific data while keeping physical laws like conservation and positivity exactly satisfied. Construct data-fitted scientific operators, surrogates and mechanism models when conservation, positivity, equivariance, admissibility or dynamical structure must hold beyond training samples. Use for constrained regression, structure-preserving learning, exact fit certificates, independent validation and conditional rollout error guarantees; separate admissibility, empirical fit, scientific identification and generalization. Not routine generic machine-learning training, dataset labeling alone, model reduction of known dynamics alone, numerical curve discovery without a learning objective or a claim of field accuracy without evidence.'
---

# Structure-Preserving Scientific Learning v1.1-local

Start with the scientific target, available observations, actual underlying mechanism class, units, protected physical law, initial/forcing distribution, target time horizon, and intended generalization. A constraint may be exact law, model assumption, or merely a hypothesis; derive or state its source before forcing it on data. Do not impose a conserved amount on a genuinely open, reactive or growing system. Keep a strong unconstrained or simpler physically sound comparator; distinguish fitting a class from discovering the true law. No connector or remote training is required by the helper.

## Fit in the right admissible class

Construct a parameterization or constrained loss that enforces the required law on all admitted inputs, not merely a penalty for violation on training data. For discrete closed nonnegative stocks, use a nonnegative column-stochastic map, not an arbitrary regression or a clipped output that silently changes the total. For continuous systems use an appropriate flux form, nullspace of conserved rows, equivariant basis, or another justified realization; a discrete positivity condition need not imply a valid continuous-time generator or embedding. For noisy data retain physically invalid readouts as observations when the observation model admits them; do not silently project the reference to improve scores.

## Identify the learned claim and verify it

Compare exact constraints and fit objective on matched data. In a finite-dimensional linear model inspect excitation/rank and possible null directions; rank deficiency does not necessarily exclude a constrained optimum, but do not claim identification without a relevant check. For a convex fit derive optimality from primal feasibility and dual/KKT relations; verify a returned certificate separately from the optimizer. If the physical class is wrong, a constrained fit can have higher error both in sample and out of sample. Return separate train/holdout losses and admissibility; never promise that exact conservation implies accuracy. Use Scientific Dataset Engineering for lineage/availability and independent partitions, Uncertainty Calibration & Abstention for valid predictive risk, Computational Numerical Discovery for conjecture/invariants, and Multiscale Model Reduction for known dynamics reduction when needed.

## Carry the law through dynamics

Show whether the fitted operator preserves positivity and mass across repeated application, under what initial conditions and forcing. A nonnegative column-stochastic M is l1 nonexpansive (on signed differences), but this need not imply mixing or convergence to a unique equilibrium. For comparison with a known equally admissible reference N, use the telescoping error bound ||M^t x-N^t x||_1 <= min(2||x||_1,t||M-N||_1||x||_1) on nonnegative x. It is conditional on a reference operator gap, not an estimated error to unknown reality. For nonlinear/learned closures use the actual Lipschitz or stability result and test distinct operating regimes; do not assume the linear bound transfers.

For admitted exact noiseless observations, [exact-fit identification under deficient excitation](references/exact-fit-range.md) constructs the sharp linear target range and attaining stochastic maps, even at rank-deficient designs. Use `scripts/exact_fit_range.py`. Distinguish an empty exact-fit set, a unique compatible map, and a target that is identified despite map ambiguity. Do not apply it to noisy-fit data.

## Executable helper

Run `python -B scripts/conservative_fit.py examples/noisy-fit.json`. Read [contract and certificates](references/learning-contract.md). Modes `fit` (exact rational globally optimal 2/3-state column-stochastic least squares for full row-rank inputs; unconstrained/equality-only matched comparisons), `verify` (check submitted KKT certificate without reoptimizing), and `compare` (exact trajectories and conditional l1 rollout bound for two known maps). Requires SymPy, no neural training, API or external data. Return a useful actual construction with admissibility, fit and uncertainty separated; give a rival or data discriminator if the law is underidentified.
