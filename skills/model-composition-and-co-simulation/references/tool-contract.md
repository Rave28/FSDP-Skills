# compose.py — bounded exact model helper

Run `python -B scripts/compose.py input.json` or JSON via stdin, using the Python standard library. No simulator APIs, remote requests, device control or external writes. Strict schemas, duplicate JSON keys and nonfinite constants rejected; invalid inputs or computation failures exit nonzero. Use integers or exact rational/plain decimal strings (no float, boolean, exponent, signed plus or whitespace). Numerator magnitude <=10^10, denominator <=10^6. Input <=1 MiB. Network 1..16 nodes and <=120 unique unordered edges, no self-loops. Repeated steps can produce rationals outside the input bounds; use the derived map with appropriate exact arithmetic or an independently justified numerical solver rather than truncating silently. Output rational strings are exact within scope. These are helper limits, not mathematical limitations on the derived theorems.

## network

    {"mode":"network","capacities":[1,1,1],"stocks":[1,0,0],"edges":[{"from":0,"to":1,"g":1},{"from":1,"to":2,"g":1}],"step":1,"method":"implicit"}

Positive capacities and step, nonnegative stocks and conductances. Zero-based endpoints; each unordered edge once (aggregate physically parallel conductances explicitly). Edge order matters for `edge-split`; orientation affects sign of transfer, not the physical undirected exchange. `explicit` uses common old potentials; `implicit` solves joint backward Euler; `edge-split` sequentially applies each pair backward Euler from updated state; `parallel-limited` forms all pair backward-Euler proposals from the old snapshot and scales them jointly along the fixed proposal ray as in exchange-laws.md. No external sources, sinks, upper capacities, physical unit checking, nonlinear coupling or adaptive time-step scheduler.

Returns stocks/potentials, signed integrated transfers in input edge order, exact stock/edge ledger residuals, before/after quadratic storage and change, nonnegative flag. Implicit method gives energy identity residual, edge-split gives a residual for each substep. `explicit_step_limit` null means no positive conductances; `uniform_explicit_positivity` is a property of the explicit method for this step and all nonnegative initial stocks, regardless of selected method. `parallel-limited` additionally returns raw proposals and maximal shared scale; other methods null. Exact residuals are calculated for the model; a zero residual does not establish accuracy. A negative stock under explicit method is an intentional counterexample, not silently clipped. `EXACT_DISCRETE_MODEL_RESULT` is a computation, not a release or field guarantee.

## reconcile

    {"mode":"reconcile","capacities":[1,2],"stocks":[1,0],"proposals":["3/4","1/4"],"weights":[1,1]}

Two stocks, positive capacities and weights. Proposal amounts have the same oriented sign, quantity units and time interval (positive means 0->1). The first is the amount the first component would debit, the second the amount the second component would credit, even if values are negative. Returns exact weighted mean, interval between zero and equalization, minimizer, new stocks, energy change, objective, and mass residual if the proposals were independently committed. This is a precommit construction, not authority to modify an actual simulator. It does not test the proposals' physical meaning or the component's ability to implement the reconciled amount.

## feedback

    {"mode":"feedback","a":1,"b":3,"decay":"1/2","sign":"negative"}

Positive a, nonnegative b, q=decay strictly between 0 and 1, sign `positive` or `negative`. Intended two-component ODE and held-input map as in feedback-and-artifacts.md. Returns exact continuous/discrete classifications, matrix, squared held-input spectral radius, and negative-feedback decay boundary when a positive boundary exists (otherwise null). Marginal refers to the stated two-dimensional model, not arbitrary defective matrices. No real-valued log/exp calculation in helper. The q input is a model parameter; choose h=-ln(q)/a for the corresponding continuous time. No physical model identification or claim about arbitrary feedback networks.
