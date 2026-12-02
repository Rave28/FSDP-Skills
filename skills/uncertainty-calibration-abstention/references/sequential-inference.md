# Sequential statistical evidence

Do not repeatedly apply a fixed-sample confidence interval or test and retain the first favorable outcome as though the original error rate still held. Define the filtration: observed past, available actions, outcome delay, stopping/selection rule, null model and eligible units. Different experimental arms, clusters, changing laws, or adaptively selected labels can violate a conditional mean assumption. A valid stopping rule cannot repair confounding, leakage, missing outcomes or an invalid likelihood.

## Bounded conditional-mean test

For 0<=X_t<=1, test the null E[X_t | F_(t-1)]<=mu, with 0<mu<1. Choose predictable lambda_t in [0,1/mu]. Then E_t=product(1+lambda_t(X_t-mu)) is a nonnegative supermartingale starting at one. Any fixed nonnegative unit-sum mixture of these processes has the same property. Ville's inequality gives P_null(sup E_t>=1/alpha)<=alpha; the inverse running maximum, clipped at one, is an anytime-valid p-value process. This is a one-sided composite null; rejection does not estimate a causal effect or imply an individual diagnosis. Do not choose the most favorable strategy retrospectively without mixture or multiplicity control.

Run `python -B scripts/sequential_inference.py examples/sequential_test.json`. Input `mode:test`, `null_mean`, `observations` (integer or rational strings in [0,1]), `alpha`, optional `bet_fractions` in [0,1] (fixed fractions of maximum stake) and `adaptive` (boolean, defaults true). The additional adaptive component uses only the past mean, with clipped stake (pastmean-mu)/(mu(1-mu)), zero at the first step. All components have equal fixed weights. The recorded path cannot prove the experiment satisfied the null model. Preselect this policy before data collection, or begin a new prospective phase; retrospective computations are demonstrations only unless the policy was already fixed.

## Bernoulli confidence sequence

For binary X_t with common constant conditional success probability p, let s successes in n observations. The likelihood ratio mixture with a uniform Beta(1,1) prior is M_n(p) = [1/((n+1) choose(n,s))] / [p^s(1-p)^(n-s)]. Under each true p in (0,1) this is a nonnegative martingale starting at one. At p=0 or 1, on the possible all-equal path the likelihood ratio is the mixture path probability <=1; impossible observed paths exclude that endpoint. The simultaneous confidence set retains p when M_n(p)<=1/alpha, optionally intersecting all previous sets. The likelihood is unimodal, so each set is an interval. For exact rational bisection, compare the likelihood directly to alpha/((n+1) choose(n,s)); return *outer* endpoints bracketing the boundary. Outer running intersections preserve coverage. An empty intersection is a possible observation; never silently reset it or adjust the confidence level. These guarantees concern coverage over repeated paths and stopping times under the model, not posterior probability.

Run `python -B scripts/sequential_inference.py examples/sequential_confidence.json` with `mode:confidence`, binary `observations`, `alpha`, optional `bisection_bits` 1..32. Both modes admit at most 256 observations; exact fractions can grow. They are bounded local prototypes, not stream services or general sequential clinical trials. For real adaptive experiments, align the sequential estimand, selection/missing-data contract, treatment randomization and actual observation filtration. Use Scientific Experiment Architect for designing acquisition; this extension owns the validity of the statistical evidence under stopping.

## Foundations

Ville's maximal inequality for nonnegative supermartingales and standard likelihood-ratio martingale inversion imply the stated time-uniform guarantees. Confidence sequences and e-processes are established concepts, not claimed inventions or evidence of model uplift. The exact finite-path tests illustrate the contracts but do not replace the analytic argument.

## Model-field boundary

Test mode requires mode, observations and null_mean; optional alpha, bet_fractions and adaptive. Confidence mode requires mode and observations; optional alpha and bisection_bits. Other fields (including custom mixture_weights and test-only fields in confidence mode) are invalid input, not implicit alternative sampling or betting semantics. The helper retains equal-weight mixture and predictable-bet arithmetic; input acceptance does not establish actual filtration or acquisition validity.
