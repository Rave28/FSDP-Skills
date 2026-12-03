# Classical channel and coding helper

All numeric inputs are bounded integers or rational strings (no floating-point literals or executable expressions). Binary vectors are lists of 0/1 integers; erasures are null. `channel` is a row-stochastic rational matrix (one row per input, one column per output), up to 16x16. No empirical channel estimation is performed.

## Capacity bracket

Use `mode:capacity`, `channel`, `input_distribution`, optional `log_terms` 4..20. Form Q=pW. If Q has a zero where any row W is positive, return OUTPUT_SUPPORT_NOT_COVERED; choose a full-output-support reference via a different p. For arbitrary input r, sum_x r_x D(W_x||Q)=I(r;W)+D(rW||Q). The second term is nonnegative; hence capacity C is at most max_x D(W_x||Q). I(p;W) is attained as an input mutual information and lower-bounds C. These are bits per use, under a finite memoryless channel law.

The helper bounds log2 of each positive rational ratio exactly. Write x=2^j y with 1<=y<2 and t=(y-1)/(y+1). The series ln y=2 sum_{l>=0} t^(2l+1)/(2l+1) has nonnegative remainder bounded above by 2 t^(2k+1)/((2k+1)(1-t^2)) after k terms. Bound ln 2 by the same formula with t=1/3; divide the positive intervals and add j. Weight by exact row probabilities. Return the lower/upper values rounded outwards to rational multiples of 10^-12; no floating-point certificate. The bracket need not be tight; change p or refine terms when useful. A capacity lower bound is not a realized finite-block error rate.

## Zero-error code

Use `mode:zero_error` and `channel`. Two inputs conflict iff their positive output supports intersect. Search subsets in decreasing cardinality and return the first independent set and a disjoint-output decoder. This is the exact largest one-use zero-error codebook on the given alphabet. It is not multi-use capacity; coding across channel uses can change the problem.

## Binary linear code and synthesis

Use `mode:code`, `generator` with k rows of length n (1<=k<=8, k<=n<=16). Enumerate all 2^k linear combinations over GF(2); duplicates reject rank deficiency. Minimum nonzero Hamming weight equals minimum pairwise distance. Optional `received` (bits or null) and `max_errors` enumerate all compatible messages. The guarantee 2e+s<d follows because two compatible codewords could differ in at most 2e known-error positions plus s erased positions. Unique compatibility is conditional on the declared error model; no compatible word is inconsistency, not successful correction.

Use `mode:synthesize`, `length`, `dimension`. Enumerate G=[I_k | P] over every binary P, with caps k(n-k)<=16 and 2^(k(n-k)+k)<=1000000. Any full-rank binary linear code has k independent columns; permute them first and change row basis to obtain systematic form without changing distance. Hence the best systematic distance is globally optimal among binary linear [n,k] codes. The code does not claim nonlinear optimality, practical efficiency, or global optimum for other metrics. All codewords of the result are independently enumerated by the `code` operation.

Foundations: Shannon's channel capacity and information inequality, confusability graph for zero-error communication, elementary coding distance and linear-code systematic form. These are established mathematics and the displayed derivations bound the implemented scope; no claim of novel information theory or model uplift.
