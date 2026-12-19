---
name: asymptotic-perturbation-analysis
description: 'Plain language: build an asymptotic approximation or perturbation expansion for small parameters, boundary layers, matched scales and error bounds in equations. Construct asymptotic and perturbation arguments when small or large parameters, competing scales, degenerate balances, nonuniform limits, boundary or initial layers, or order-of-limits changes determine a scientific result. Use for distinguished scalings, matched or uniformly valid expansions, singular perturbations, error and remainder certificates, and asymptotic approximations of equations, integrals or fields. Separate formal series, existence of a branch, pointwise and uniform bounds, and actual numerical or physical evidence. Not ordinary numerical curve fitting, routine Taylor expansion, hidden-state model reduction alone, or time-complexity analysis of algorithms.'
---

# Asymptotic & Perturbation Analysis v1.3-local (grouped tilt, empirical constraints and fast exchange)

Construct an approximation that explains the relevant scale and has a declared regime of validity. Prefer an exact solution when it is as informative. Use these operations selectively, without treating every small parameter as a regular perturbation.

## Bind the limit and target

Specify the exact equation/operator, domain, small or large dimensionless parameters, boundary and initial conditions, branch, dependent quantities, target norm or observable, and what else may vary with the parameter. Distinguish pointwise, uniform, relative, integrated, derivative, long-time and parameter-dependent-domain limits. A limit at fixed x need not describe x=x(epsilon). Test alternative paths to a multi-parameter limit before exchanging orders. Establish well-posedness or make the approximation claim conditional on it.

## Find the distinguished scales

- Nondimensionalize with actual scales. Write competing terms and their exponents in the proposed scaling. A nonzero algebraic leading coefficient generally requires at least two minimal-order terms to cancel; retain all viable balances, including large branches, and check subleading signs and real/physical admissibility. A multiple leading root may split, disappear or require a new scale. Do not equate a formal balance with a physical branch.
- Construct inner coordinates around boundaries, initial transients, turning points, resonances or degenerate manifolds when regular terms cease to satisfy the governing conditions. Match the common limit in an actual overlap region, then subtract shared terms for a composite. Verify both boundaries and residuals; matching alone is not an error theorem. If an exponential, logarithmic or multiple-scale term is missing from a power-law ansatz, change the representation instead of declaring impossibility.
- In integral or wave problems, identify actual contributing stationary points, endpoints, saddles, oscillatory cancellation, or coalescing scales. State phase/amplitude regularity, contour and Stokes/turning-point restrictions when relevant; use integration by parts, localization or a justified uniform approximation. Do not force a generic saddle approximation on a singular endpoint.

## Upgrade the expansion into a conditional certificate

For an approximate root or field u_app, compute the actual residual and boundary/initial defect in the intended model. Convert these to an error only using a justified inverse/stability/comparison bound with its parameter dependence. A residual O(epsilon^k) with inverse norm O(epsilon^-r) may yield only O(epsilon^(k-r)). Account for nonlinear remainders, branch uniqueness, and the norm on the original domain. Use a barrier, maximum principle, contraction, coercivity, analytic implicit function, or energy inequality when its premises hold. If no uniform bound is available, state the precise formal or pointwise conclusion and unresolved step; do not infer a proof from a plot or two refinement ratios.

Read [worked balance and boundary-layer contracts](references/perturbation-contracts.md) for exact constructions. Run `python -B scripts/perturbation.py examples/balance.json` to find leading-power candidates with exact real-root isolation; `examples/branch.json` for a uniform rational branch certificate; `examples/boundary.json` for a boundary-matched reaction-diffusion polynomial approximation with an exact maximum-principle residual bound. The first mode uses SymPy exact real polynomial isolation; the latter two use rational arithmetic. The helper is limited to finite polynomial algebra and the declared scalar linear BVP, not arbitrary asymptotic series, PDEs, fluid flows, or numerical hardware validation.

## Compose without duplication

Use Computational Numerical Discovery for discovering numerical laws or certifying general finite polynomial roots/ranges from a numerical candidate, Multiscale Model Reduction for eliminated-state closure and reduced dynamic models, Dynamical Stability & Reachability for stability of a specified evolution, Physical Inverse Design for realizable architecture, and Algorithmic Design & Complexity for computational resource scaling. Here the central object is the limit structure and approximation error in the original problem. Invoke another owner only for a separate consequential obligation.

Return the scales, branch and domain, approximation with matching or leading equation, exact/conditional remainder or obstruction, counterexample to a tempting nonuniform claim where useful, and one relevant validation/next derivation. Separate source theorem, derivation, numerical sample and experimental claim. Preserve the useful formal approximation when a certificate is too weak; refine the bound or representation rather than silently changing the target.


## Optional matched exponential probability scales (v1.1)

When a rare-event asymptotic lacks a valid interior saddle or lower exponent, construct a change of measure on the actual joint law. Match support, likelihood ratio and information/conditioning; under the new law make a constrained event typical with subexponential probability, and bound its likelihood weight from both sides. Distinguish a matched logarithmic exponent from a finite probability or uniform boundary limit. For independent grouped Bernoulli trials, [grouped large deviations](references/grouped-large-deviations.md) derives the exact rational finite tail interval, matched fixed-interior rate, deterministic endpoints, and strict mean-matching heterogeneity contrast. Optionally run `python -B scripts/tilted_tail.py examples/tilted-tail.json`; a zero lower bound can be inconclusive and supplied tilt need not be optimal. Shared latent correlations invalidate the product tilt even if all marginal probabilities match. Direct convolution may be stronger for small finite counts; do not make tilting obligatory. Use Certified Generative Observer for discovering conditional conservation laws and stopping identities, Rare Event Engineering for actual reliability design and Uncertainty Calibration for sequential statistical validity. No general dependent-process, model-fitting or field guarantee.

## Optional recovered operation

Use [constrained empirical-law rates](references/constrained-empirical-law-rate.md) when finite order constraints determine a fixed-fraction large-deviation limit. Obtain both an upper and lower rate witness, retain the exact outside-survival factor, and distinguish a fixed interior fraction from endpoint and moving-critical regimes. Keep the existing grouped probability tilt operation; neither implies a field cascade law.

## Coupled small-parameter and step limits

When a communication step competes with a fast physical timescale, use [fast-exchange limits](references/fast-exchange-limit.md) to separate exact sampled evolution, an invariant-preserving discrete map and a uniform approximation. Derive a bound in the ratio h/epsilon and test a fixed-ratio path before exchanging limits.
