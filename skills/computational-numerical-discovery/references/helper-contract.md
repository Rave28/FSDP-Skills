# Optional exact local helper

Run from the Skill directory with Python 3.9+ (standard library only):

    python -B scripts/numerical_discovery.py scan examples/parameter-scan.json
    python -B scripts/numerical_discovery.py relations examples/oscillator-invariant.json
    python -B scripts/numerical_discovery.py relations examples/parameterized-invariant.json
    python -B scripts/numerical_discovery.py refine examples/refinement.json

JSON objects use integers or exact rational strings (e.g. "-3/4", "1.25"). Decimal strings are mathematically exact as supplied, not automatically accurate measurements. Floats, booleans, exponent strings, duplicate JSON keys and nonfinite constants are rejected. File limit 2 MB, bounded lists and exponents; use modest authorized inputs; the helper is not a resource-isolation sandbox and large exact rational elimination may still be expensive. Output is JSON, exact values are strings, errors exit nonzero. Input file read only; no network, arbitrary expression evaluation or external code execution. The examples are public development examples, not secret validation data.

## scan

Input fields: lipschitz (nonnegative rational), samples (2..256 objects with x,lo,hi). Unique positions; sorted internally; intersect repeated admitted observations first, or keep shared primitive constraints in a different model. Domain is the interval between outer samples. Inconsistent bounds return a pair witness, not silently repaired data. Otherwise report tightened point ranges and sharp min/max across each closed adjacent cell. Classifications STRICTLY_POSITIVE, STRICTLY_NEGATIVE, ZERO_GUARANTEED_BY_ENDPOINTS, ZERO_POSSIBLE_NOT_ESTABLISHED. zero_attainable means there exists a compatible function with a zero, not that actual function has one. next_midpoint is optional subdivision, not optimality. Prove the Lipschitz and measurement bounds independently. No uniqueness or field claim.

## relations

Input kind="relation" for rows of state vectors or "invariant" for pairs [before,after] of state vectors; terms is a list of 1..32 distinct exponent vectors (dimension 1..6, each exponent integer 0..8, total <=12); train nonempty up to 256 rows, optional holdout up to 256 rows. Constant monomial disallowed in invariant mode; parameter-only terms can still be trivial. Output training rank/dimension and integer primitive basis vectors (first nonzero positive), holdout residual matrix [holdout record][training basis vector], exact repeat count, and combined rank/dimension/basis labeled post-holdout. These are algebraic facts about supplied samples/library only. Coefficient vectors correspond exactly to input term order. A new relation with a narrower combined space is revised, not independently held-out verified. No claim of functional independence of nonlinear invariants, approximate regression, or law identification outside library. For parameterized example the state is [q,p,h] and h is unchanged in a transition; its own conservation is not a discovery.

## refine

Input levels: 2..256 pairs [h,Q(h)] with positive strictly decreasing h. Optional order integer 1..16 for assumed-order Richardson estimate using final two levels. Optional future_contraction rational rho in [0,1) is a separately justified statement about *every* future absolute increment relative to the preceding one. Output signed increments, absolute ratios (null when denominator zero), optional Richardson estimate, optional conditional tail radius and limit interval. The ratio array does not prove contraction; the estimate does not prove asymptotic convergence or correct model. Missing assumptions yield nulls, not invented bounds. Do not set rho from observed ratios without a mathematical reason for the entire tail.
