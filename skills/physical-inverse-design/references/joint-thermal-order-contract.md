# One intact thermal inventory, multiple operating cases

## Scope and design variables

Retain the original one-dimensional, unit-area, linear conduction model and exact first transmitted-heat-flux moment from [thermal-order-design.md](thermal-order-design.md). All cases have the same identified physical layers and thicknesses; conductivity and volumetric heat capacity may differ by case. Each case defines its own resistance coordinate, total resistance and moment kernel. Choose **one** permutation before the operating case is realized, without cutting or changing layers. Optional first/last layer identities and unordered forbidden-neighbor pairs restrict the design class. No probabilistic averaging or case-dependent order is authorized by this model. Use one consistent unit system in all cases.

A target is a finite set of inclusive delay bounds, lower, upper or both, per case. Finite scenario coverage is not a theorem about intermediate material properties, a continuum uncertainty set, thermal contact, an entire transient, or fabricated performance. If bounds have other units or the objective prioritizes some margins differently, do not silently scalarize them using this helper.

## Exact shared-order construction

For case j, write `ell_ji=h_i/k_ji`, `w_ji=k_ji*c_ji`, `R_j=sum_i ell_ji` and `J_j(r)=r^2/2-r^3/(3*R_j)`. The full resistance length of a subset S is `r_j(S)=sum_(i in S) ell_ji`, independent of its ordering. Appending intact layer i contributes

    delta_j(S,i) = w_ji [J_j(r_j(S)+ell_ji)-J_j(r_j(S))].

Retain a vector of exact accumulated moments for **the same prefix order**. For each subset, append every unused admissible layer, adding its vector of increments. When forbidden neighbors are present, retain the last layer identity as part of the state; fixed outer faces depend on depth and layer identity. Two prefixes with identical state and identical full moment vector have identical legal suffixes and increments in every case. Merge exactly those labels, sum their permutation multiplicities, and retain a deterministic lexicographically first witness. Do not merge on marginal minima/maxima or on an arbitrary norm of the vector. Induction shows every admissible full permutation appears, with its exact vector and multiplicity, and no nonpermutation is created. Final labels may be merged across last identities because the order is complete.

For a delay vector t, let `m_j(t_j)` be the minimum of `t_j-L_j` for a supplied lower bound and `U_j-t_j` for a supplied upper bound (omit missing sides). Let `m(t)=min_j m_j(t_j)`. The design objective is the maximum common additive slack in delay units:

    M = max over legal permutations p of m(t(p)).

For a nonempty order family, `M>=0` iff a common order exists. A maximizing order and the binding scenario/sides give an exact attainable boundary; `M<0` is a scoped infeasibility certificate, established by the exhaustive label recurrence, not by a single failed candidate. If no structural order exists, return a distinct status with no margin. Per-case extrema, counts of individually feasible orders, best margins and independent witnesses reveal why combining separately optimal designs would be invalid. If every case is individually feasible but M is negative, the obstruction is joint. A single target band between discrete extrema may itself be unattainable. Zero margin is feasible.

Arithmetic is exact: per case, rational lengths and weights are scaled by common denominators into integer prefix costs using the original thermal-order formula. Terminal costs are converted to exact rational delays; witnesses are replayed with the original moment evaluator. The method stores distinct joint vectors and counts, not every individual ordering when labels coincide. In the worst case labels may still grow factorially: for n layers the number of prefixes is at most `sum_(d=0)^n n!/(n-d)!`. The code is bounded to eight layers and four cases; no heuristic truncation or large-instance claim. For larger problems use a justified exact bound, alternative search or explicitly qualified approximation, not a false infeasibility result.

## Worked contrast

Use `examples/joint_thermal_order.json`, with five equal thicknesses 1/5, unit conductivity, heat capacity 1 except A in case warm and B in case cold, where capacity is 6. All numbers are normalized model quantities. The total resistance in each case is 1. The high-capacity layer's possible delays (outer, inner, center position) are 19/75, 28/75, 31/75. The requested band in both cases is [27/75,29/75]. Both A and B must occupy the two inner noncentral positions. One witness is C,A,D,B,E; both delays equal 28/75 with optimal common slack 1/75. There are exactly 12 feasible permutations out of 120. Each separate scenario admits 48 permutations; only eight distinct joint vectors occur. This witness is neither individual minimum nor individual maximum. The result uses the same intact inventory, not an ideal split.

If both lower bounds are tightened to 31/75 and the upper bounds removed, each case separately admits 24 permutations, but only one of A or B can be central. The optimal common slack is -1/25; no common order meets both thresholds. A weaker common target 28/75 is attainable. This is a design-class obstruction and a quantified relaxation, not a material defect. No claim of a globally novel result or real-device validation.

## Executable contract

Run from the Skill root:

    python -B scripts/joint_thermal_order.py examples/joint_thermal_order.json
    python -B -m unittest discover -s tests -p test_joint_thermal_order.py -v

Input JSON (128 KiB maximum): required `scenarios` (1..4), each `{id,layers,delay_min?,delay_max?}`. Each `layers` is the original thermal-order layer schema with 1..8 unique `id` values and positive exact `thickness`, `conductivity`, `volumetric_heat_capacity`. IDs and thickness by ID must match across cases; input order does not determine the design. Each case has at least one nonnegative exact bound, and any two-sided band is ordered. Integers and bounded fraction/decimal strings only (same rational bounds as the original helpers; no bool, floats, duplicate keys or nonfinite numbers). Optional `first`, `last` are known layer IDs, and `forbidden_neighbors` is a list of unique unordered pairs of distinct known IDs. Structurally impossible but syntactically valid restrictions are reported, not repaired silently.

Outputs: `FEASIBLE_COMMON_ORDER`, `NO_COMMON_ORDER_IN_MODEL`, or `NO_ADMISSIBLE_LAYER_ORDER`; exact count of admissible permutations, distinct full delay vectors and feasible permutations; `best` (max-min witness, case delays, worst margin and binding scenario/sides) or null when there is no structural order; separate scenario diagnostics and exact computation counts. Deterministic lexicographic tie-breaking only. Counts distinguish labeled layer permutations from different physical material patterns or unique vectors. There is no external input other than the declared file. Input errors exit 2, internal invariant failures exit 3. No network, installation, experimental control, fabrication instruction or physical safety claim.

The preserved tests exercise original static inverse designs, robust one-link sizing, thermal ordering and reversible protocol designs. New tests compare all 2,622 admitted permutations of 36 generated small multi-case inventories against independently coded exact Simpson integration and brute-force legal-order filtering. They also verify the interior-band witness, joint obstruction, unattainable single band, face/neighbor exclusions, exact endpoint equality, count multiplicities and malformed inputs. These checks support the finite model and implementation, not a model-method benefit or measured material behavior.
