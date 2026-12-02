# Exact helper contract: calibration.py

Run `python scripts/calibration.py path/to/input.json` or pass JSON on stdin. Standard library only; no network or writes. A nonzero exit with INPUT_ERROR is an invalid/unsupported input, not a scientific negative result. All inputs are closed schemas; duplicate JSON keys rejected. Use integers or strings like "1/20", "0.05", "-2" for exact quantities, not JSON floats, booleans, exponents, whitespace or signed plus. Magnitude of numerator <=10^18, denominator <=10^6, lexical length <=64. Up to 2000 units, 12 policies and 12 exclusive groups; 8 MiB input. Extremely large exact output fractions can hit Python's integer-string limits and fail closed; reduce or choose another justified exact representation, not arbitrary rounding. Approximate printed p-values can underflow to zero; the decision comparisons are exact fractions. No arbitrary thresholds or risk budgets are supplied by the tool.

## conformal

    {"mode":"conformal","scores":[0,1,[1,2],3],"alpha":"1/5"}

Each score is one finite rational or a nonempty list (<=100) of finite compatible scores for ONE unit. The list maximum is a conservative upper score. The list must include the true score or at least a justified upper bound. Return the finite-sample rank, threshold as exact string or null meaning +infinity (explicit `threshold_kind`), and conditional lower coverage. Apply the same inclusive score to test labels. A null threshold is NOT missing data or zero; output the full target set. No actual labels or score functions are inferred here.

## probability-audit

    {"mode":"probability-audit","bins":[0,"1/2",1],"rows":[
      {"id":"r1","p":"1/4","label":0},
      {"id":"r2","p":"3/4","label":null}]}

Unique IDs, fixed bin edges strictly increasing from 0 to 1 (<=100 bins), binary label 0/1 or null unknown. Bins left-closed, right-open except last right-closed. Return counts, mean forecast, realized frequency bounds and Brier bounds. Empty bins null. These are finite-sample descriptive intervals, not confidence intervals; do not declare the model calibrated from them. All unknown binary completions allowed independently for sharpness.

## policy-audit

    {"mode":"policy-audit","policies":["candidate-a"],"groups":["regime-1"],
     "risk_limit":"1/20","coverage_floor":"7/10","failure_budget":"1/20",
     "rows":[{"id":"u1","group":"regime-1","outcomes":{"candidate-a":"ok"}}]}

Use the complete predeclared roster; no missing policy outcomes, unlisted groups, duplicate IDs or reserved __overall__ name. Each unit belongs to exactly one declared group. Overall is added automatically. Outcomes must be ok (accepted known correct), error (accepted known wrong), unknown (accepted but unresolved loss), or abstain (known unaccepted). Any timeout or failure must be classified under the predeclared contract without deleting the row or silently treating it as a correct rejection. Unknown acceptance itself cannot be represented faithfully; resolve it or use a different analysis. Risk, coverage, and failure budget strictly between zero and one. Reports exact empirical fractions, worst-case accepted-error count, approximate p-values and exact decision flags. `CONDITIONAL_CRITERIA_MET` indicates at least one policy passes all declared tests; `NO_POLICY_MEETS_DECLARED_TESTS` is not proof of unsafe policies or impossibility. With no accepted rows risk p-value and empirical risk are null. Zero rows in a declared group prevent eligibility. The function cannot verify iid sampling, reference truth, data split independence, fixed roster, group representativeness, population stability, or operational authorization. Never construct audit rows from imagined successes.

## shift

    {"mode":"shift","risk_upper":"1/20","coverage_lower":"4/5","tv_upper":"1/25"}

Requires source bounds and a justified joint TV bound in [0,1]; positive source coverage lower bound. Returns exact target risk upper and coverage lower as rational strings plus whether positive target acceptance follows. The target risk is conditional on positive acceptance. It neither estimates nor verifies TV. Interpret the bounds as simultaneous valid premises, not outputs measured by this helper.
