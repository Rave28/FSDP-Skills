# causal_bounds.py — exact finite population-law calculations

Run from the Skill directory: `python -B scripts/causal_bounds.py references/examples/iv.json` (or pass JSON on stdin). Python 3.10+ standard library; no network, files written, model provider or training. Only explicit exact binary population masses. Use bounded integers, plain decimal strings, or rational strings (e.g. `"1/10"`); no JSON floats, booleans, scientific notation, negative probabilities or duplicate keys. Denominator <=10^12 after reduction; input <=64 KiB. Every four-cell table must sum exactly to one; the order is (D,Y)=(0,0),(0,1),(1,0),(1,1). No silent normalization or pseudocounts. If probabilities are estimates, address uncertainty separately. Unknown probabilities are not zero.

## observational

    {"mode":"observational","joint":["1/2",0,0,"1/2"]}

Requires consistency, binary potential outcomes, no interference; arbitrary confounding/assignment. Returns sharp ATE interval, sign and association (null if undefined), and endpoint population weights with keys D,Y(0),Y(1) as three bits. No adjustment or causal graph inferred.

## iv

    {"mode":"iv","arm0":["1/2","1/5","1/5","1/10"],
     "arm1":["1/10","1/5","2/5","3/10"],"monotone":true}

Requires exact common-population arm distributions given independent Z with both arms possible, binary consistency, exclusion, no interference. A required boolean `monotone` restricts D(0)<=D(1) when true. False does not impose monotonicity; it does not waive other assumptions. Returns `EXACT_MODEL_BOUNDS` with intervals for ATE, fraction with Y(1)>Y(0) (benefit when higher Y is desirable), fraction with Y(1)<Y(0) (harm under that convention), complier and defier mass. Each lower/upper witness maps four-bit D(0),D(1),Y(0),Y(1) to positive rational population weight. Reproduce both tables from the same weights. Each endpoint is sharp; joint endpoints of different objectives are not automatically one world. `ate_sign` certifies positive, negative or exactly zero only when the entire interval warrants it; otherwise `unresolved_strict_sign` (including nonnegative/nonpositive intervals touching zero). First stage, assignment effect, Wald ratio, and LATE are separate outputs. `wald_ratio` null if first stage zero. `late` null unless monotonicity and positive first stage; never relabel LATE as ATE.

Residual optimality potentials use nodes 0..3 for arm 0 cells, 4..7 for arm 1 cells, 8 source, 9 sink. Use cost equal to the reported objective for lower, negative objective for upper. Source-left and right-sink arcs of capacities equal to the given marginal masses, type arcs capacity 1. On any positive-capacity residual arc (including the reverse of each positive-flow edge) check cost+pi[u]-pi[v]>=0. The witness verifies feasibility, the potentials prove optimality in the model. See response-types.md for the proof. `INCONSISTENT_MODEL` returns a cut, with left supply > reachable right demand and no allowed type leaving left to a right outside cut. It emits no causal bounds. `SEARCH_LIMIT` is an incomplete optimization (512 augmentations), no bounds. Internal failure is not a scientific verdict.

## monotone-bridge

    {"mode":"monotone-bridge","arm0":["1/2","1/5","1/5","1/10"],
     "arm1":["1/10","1/5","2/5","3/10"],"never_y1":["3/4",1],
     "always_y0":["1/4","1/2"]}

Monotone IV premises apply automatically. Optional `never_y1` and `always_y0` are closed intervals of possible missing conditional means in the original corresponding response strata. Omit unknown means to retain [0,1]. Do not supply a conditional mean for a zero-mass stratum. Supply only bounds justified by additional causal evidence; the tool cannot establish the bridge or verify joint admissibility beyond its declared rectangular assumption. Returns sharp ATE interval, endpoint type weights, known term K, stratum masses, width and sign, plus first stage, assignment effect and LATE if defined. No independent benefit/harm bounds are computed with these added constraints. Nonnegative complier marginal compatibility check can return `INCONSISTENT_MODEL` without an ATE. See causal-bridge.md for constructive proof and experiment boundary.

Unknown fields and invalid inputs produce a nonzero CLI exit with INPUT_ERROR. The program does not discover a DAG, estimate population laws, test randomization/exclusion, infer individual causal response, correct data quality, solve continuous/multilevel or general counterfactual models, or authorize an intervention. Use the declared model only when it matches the scientific problem. If support fails or additional constraints matter, choose a suitable method or give a qualified result.
