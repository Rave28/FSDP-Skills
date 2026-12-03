# Composed linear-fault certificates (TRANSFER-002)

## The operation

When the intended result is a fixed linear input-output map and omissions or alterations occur at known stages, test the *consequence* of a fault rather than enumerating all trajectories. Use a direct answer when the chain is trivial. The general exact-map operation belongs to Scenario & Oracle Engineering; the source consensus entropy argument remains an optional mathematical proof pattern, not a general reliability law. Rare Event & Reliability Engineering owns failure probabilities and support coverage; Robust Intervention Designer owns synthesis of a recovery policy. Do not require those peers for this certificate.

Admit real parameters z in R^d, an initial state x0=E*z, a fixed ordered sequence of square state matrices P1,...,PT and a readout y=R*xT. The specified target map is G; first require R*PT*...*P1*E=G. Neither invariant errors nor an incorrect nominal map establish correctness. For each stage i declare distinct local alternatives as additive matrices D_(i,a), including a missing operation whenever its exact replacement minus the nominal stage map is known. An arbitrary subset at a **single** stage is modeled by Pi+sum_a D_(i,a). This additive realization is a premise, not a consequence of locality. Disjoint simultaneous pair averages in the source theorem satisfy it; sequential overlapping operations generally do not. If only particular subsets are feasible, check those exact alternatives separately; do not overstate physical coverage of the larger algebraic menu.

## Exact local and interacting effects

Define A_i=P_(i-1)...P1*E and B_i=R*PT...P_(i+1), with empty products omitted. A single fault changes the output map by

    L_(i,a) = B_i * D_(i,a) * A_i.

It is invisible for every z iff L_(i,a)=0. For D=u*v^T this is equivalent to B_i*u=0 OR v^T*A_i=0. The prefix can make the perturbation unexcitable; the suffix or readout can erase it. Either is sufficient, both can hold. This disjunction is not necessary for a general higher-rank factorization: contributions can cancel internally. The exact product test remains valid. If L is nonzero, choose any nonzero column j. The input z=e_j, initial x0=E*e_j, has a nonzero output change L*e_j. This is an exact witness, conditional on being able to prepare that input.

Because the output map is affine in the replacement of one stage, all additive subsets at stage i are invariant iff every singleton L_(i,a)=0 (including the empty subset). This covers 2^m_i subsets by checking m_i maps. It is not an empirical test count or a universal running-time gain. Whole-group immunity alone only tests sum_a L_(i,a)=0, allowing nonzero cancellation. Do not confuse the two fault contracts. An empty menu has no declared nonempty cases.

For i<j, one fault at i and one at j have total effect

    L_i + L_j + B_j*D_j*(P_(j-1)...P_(i+1))*D_i*A_i.

The last term is the interaction. Two individually invisible faults may be jointly visible. Conversely two visible faults can cancel. Check the sum, not just the interaction or singleton verdicts. For adjacent stages the middle product is the identity. This is exact for the given two-fault class; it says nothing about three or more faulted stages, multiple omissions at each of two stages, or state-dependent replacements. A simple projection P=diag(1,0) repeated twice with each omission restoring diag(0,1) is a useful adverse case: either singleton is harmless, both restore the eliminated coordinate. Whole-stage and local-fault entropy lower bounds in the source averaging problem additionally require stochasticity, exact consensus and a telescoping information increment bound; they do not follow merely from the product identity.

## A constructive common probe without searching a finite test menu

For m>0 visible singleton maps L_f on R^d, select a nonzero row from each. Let z(t)=(1,t,...,t^(d-1)), t in [0,1]. Each selected row applied to z(t) is a nonzero polynomial of degree at most d-1, hence has at most d-1 distinct real roots. The union has at most K=m*(d-1) roots. At least one of K+1 distinct rational grid points k/K (k=0,...,K) works for every selected row. If K=0 use t=0. Test the chosen z against every visible map. This constructs a single exact probe in the parameter box [0,1]^d, not a stochastic experiment, optimal noise-robust probe, unique fault identifier or physical feasibility guarantee. It detects every visible declared singleton against a known nominal response, but two distinct faults may yield the same output. If inputs must obey a different coupled feasible set or the output is noisy, derive a new construction/margin with actual constraints; scaling can change detectability in noise. Never use arbitrary prepared inputs in an unsafe or unauthorized real system. Invisible faults remain invisible to the declared target, not necessarily to another output or intermediate state.

## Executable interface

Python 3.10+ standard library, no network or writes except stdout. From the Skill root:

    python -B scripts/linear_fault_oracle.py examples/redundant-projections.json
    python -B scripts/linear_fault_oracle.py examples/canceling-corrections.json
    python -B -m unittest discover -s scripts -p test_linear_fault_oracle.py -v

Required JSON keys: `input_basis` (n by d), `readout` (m by n), `target` (m by d), `stages` (ordered nonempty array). Optional boolean `check_cross_stage_pairs`, default false. A stage is exactly `{id,nominal,faults}`; nominal is n by n; faults is a list (possibly empty). A fault is exactly `{id,delta}` (n by n) or `{id,left,right}` (two length-n vectors, outer product left*right^T). Stage IDs are distinct and fault IDs globally distinct. All dimensions 1..12, at most 24 stages and 64 total faults, IDs at most 128 characters, JSON at most 1 MiB. Use integers or exact fraction strings, not floats/bools. The Python API also accepts Fraction. Duplicate JSON keys, unknown fields, malformed dimensions and nonfinite literals are rejected. Pair analysis is optional and capped at 32 total faults; the single-stage calculation still returns when pair analysis is limited. Large rational arithmetic can be expensive even within the caps; use a suitable alternative derivation or checker, not an unsupported universal efficiency claim.

Top-level `status` is `SINGLE_STAGE_ROBUST` iff nominal target equality and every declared singleton map vanishes, with at least one declared fault; `SINGLE_STAGE_COUNTEREXAMPLE` if nominal matches but a singleton differs; `NOMINAL_MISMATCH` if the nominal map differs; `NO_DECLARED_FAULTS` for a correct nominal map with no fault menu. `nominal_error` is nominal minus target. `singles` includes each exact effect, invariant flag, and a counterexample (parameters, initial state, nominal output, difference, perturbed output) if visible. `rank_one_reason` is `PREFIX_ANNIHILATED`, `SUFFIX_ANNIHILATED`, `BOTH_ANNIHILATED`, `VISIBLE` for factored faults; null for full matrices. `groups` records separately the full additive sum and the all-subsets property, with menu size. `pair_status`: `CHECKED`, `NO_CROSS_STAGE_PAIRS`, `PAIR_LIMIT`, `NOT_REQUESTED`. When checked, `cross_stage_pairs` includes one fault from each of two distinct stages, actual effect, interaction term, and `joint_only_visible` when both singleton effects vanish but the joint effect does not. It is a separate result, not covered by the top-level single-stage status. `common_single_probe` is null if none are visible; otherwise exact parameters and differences for all visible singletons. All rationals serialize as strings. `physical_feasibility_checked` and `actual_fault_injection_executed` are always false. CLI exit 0 means analyzed, not necessarily robust; malformed input exit 2 with `INVALID_INPUT`.

## Worked cases and use boundary

`redundant-projections.json`: two identical three-state filters remove two nuisance channels, preserving one signal. A failed local correction restores one nuisance coordinate. All four singleton faults and all six nonempty subsets within a single stage leave the output target unchanged. The two cross-stage pairs that restore the same nuisance coordinate are visible; restoring different coordinates remains invisible. This synthetic case proves the difference between fault scopes without an implementation run or instrument claim.

`canceling-corrections.json`: a fixed map with three declared additive alternatives whose sum is zero. The group omission is invisible but every singleton is visible; the common polynomial-curve input is an exact discriminating probe. These are algebraic perturbations, not presumed independent physical omissions. The construction does not distinguish all mechanisms from each other.

No extension to adaptive schedules, nonlinear maps, stochastic noise, arbitrary repeated-fault histories or safety guarantees. No assumption that every modeled perturbation is physically realizable or exhaustive. For nonlinear dynamics a local derivative certificate is not a global all-input proof. For uncertain matrices use a justified joint model; do not multiply independent ranges that share parameters. Use separate field qualification for an actual device.

## Evidence and origin

Source: FSDP-CONSENSUS-LOCAL-ERASURE-001, 2026-11-29, `fsdp_consensus_fault_001/RESEARCH_RESULT_EN.md`, and the supplied receiving note `CURRENT_STATE_AND_OPERATION_CUE(1).md`. The source establishes the prefix/suffix factorization, exact singleton criterion and arbitrary subset of one matching. Its receiving note reports same-code replay of 11,110 schedules and a complementary structural check; this adoption does not rerun them. The projected input-output extension, two-stage expansion and polynomial-root probe above are direct derived consequences with new local tests, not reopening the consensus theorem. The source entropy proof remains domain-specific. No claim of worldwide novelty, actual network performance, or causal improvement of model behavior.
