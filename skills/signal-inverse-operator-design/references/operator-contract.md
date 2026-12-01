# Operator and filter contract

## Mathematical certificate

For real rational A (m by n), c and symmetric positive-definite R, feasibility is A^T w=c. If z is in ker A and c^T z differs from zero, normalize it to c^T z=1: x and x+z give the same exact record. Otherwise take independent columns B of A and corresponding target entries d. Set w=R^{-1} B (B^T R^{-1} B)^{-1} d. Dependent constraints follow from c annihilating ker A. Extend the multiplier by zeros to obtain Rw=A lambda. For any feasible v, (v-w)^T A=0, so v^T R v-w^T R w=(v-w)^T R(v-w)>=0. SPD makes the optimum unique. Zero target is allowed; no Gaussian assumption is necessary for the variance claim. A covariance is not a hard noise bound or a confidence interval.

## JSON interface

Run `python -B scripts/signal_design.py INPUT.json` or pass JSON on stdin. Use strict JSON; duplicate keys, nonfinite values, unknown fields, booleans as numbers and arbitrary expressions are rejected. Rational entries are integers, decimal JSON numbers, or bounded strings such as `"-1/3"`; input numbers have a lexical and 512-bit cap. Dimensions at most 24, no remote actions. Unsupported input exits 2. Arithmetic uses SymPy rationals.

- `linear`: `operator`, `target`, `covariance`, optional `readings`. Operator rows are actual scalar observations, target length equals column count; covariance m by m, readings length m. `MINIMUM_VARIANCE_UNBIASED` returns weights, dual, rank, exact variance, optional estimate. `TARGET_NOT_IDENTIFIED` returns normalized null witness. Check SPD independently of feasibility.
- `deconvolution`: `kernel`, `source_length`, `sample_indices` (distinct zero-based indices of full linear convolution), `target`, `covariance`, optional `readings`. Operator A_ij=h[sample_i-j] if that index is within the kernel and zero otherwise. This is finite zero-extended source, not circular or unknown initial conditions.
- `fir`: `taps`, `covariance`, optional `readings`, `constraints` (1..32). Each constraint is `{kind:"moment",degree:0..12,value:rational}` for sum_j j^k w_j; or `{kind:"quarter-frequency",bin:0..3,real:rational,imag:rational}` for H(k*pi/2)=sum_j w_j exp(-i k*pi*j/2), real weights, causal index j=0..m-1. Return exact responses at four bins. `INCOMPATIBLE_FILTER_CONSTRAINTS` provides dependence witness; it is not a noise failure. Moment indices have no implicit physical time unit.

## Worked contrasts

`fir.json`: four taps, independent variances (1,1,4,4), unit DC and zero Nyquist response. Exact weights (2/5,2/5,1/10,1/10), variance 2/5. Equal weights meet the same constraints but variance 5/8. The variance reduction is 36% under these stated covariances; not a claim about SNR in an unknown band. Response at pi/2 is (3/10,-3/10), not zero. A constraint demanding imaginary DC gain 1 is impossible with real taps.

`aliased.json`: observations x1+x2 twice, target x1. Null witness (1,-1) changes x1 by one. Sum remains identifiable. `deconvolution.json`: full [1,1] convolution, target x1-x2; endpoints suffice, middle measurement does not improve variance under the declared symmetric covariance. Estimate -1, variance 2.

For a real deployment independently justify sensor noise, time alignment, acquisition support and model class, and test actual filter frequency response across the necessary band. Reference construction and statistical calibration remain separate. These are standard row-space, Gauss-Markov and finite-response arguments, derived here for the declared scope; no external empirical evidence or claim of novelty.
