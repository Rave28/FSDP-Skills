---
name: algorithmic-design-and-complexity
description: Construct algorithms and their resource/correctness arguments when the computational model, decomposition, parameter dependence, reductions, adversary lower bounds or approximation guarantees change the answer. Use for new algorithm design, exploiting structural width or sparsity, deriving recurrence invariants, mapping solutions between problems, proving scoped complexity bounds or identifying the cost of information, memory or computation. Distinguish a finite optimization result, asymptotic guarantee, model-specific lower bound, implementation performance and unproved hardness. Not routine coding, profiling, generic constraint synthesis, or solving a declared optimization model without an algorithmic question.
---

# Algorithmic Design & Complexity v1.4-local — cumulative common-scalar winner frontier (preserves HXSK and ACK width operations)

Own the operation of constructing a computational procedure with its correctness and resource scope. Start from a direct adequate algorithm where one exists; do not force an exotic method or a hardness argument.

## Bind the computational model

State the input family, encoding (including numeric bit length), required output and approximation/error contract, available queries/operations, randomness, memory and relevant size/structure parameters. Distinguish worst-case, amortized, expected, output-sensitive, parameterized and observed costs. A unit-cost arithmetic operation is not automatically a constant-time bit operation. Keep preprocessing, input reading, certificate generation and reconstruction costs visible when material.

## Construct from structure

- Find a sufficient interface between processed and unprocessed subproblems. Preserve future feasibility AND incremental objective; merge partial states only with a proof that every admissible continuation has the required corresponding outcome. Store a realizable witness or recovery pointer. For a graph order, exploit the active frontier instead of storing every processed choice; measure the width of that order, not the unknown minimum width. Use the [frontier recurrence and reduction contracts](references/algorithm-contracts.md).
- Compare alternative decompositions: divide-and-conquer, separator/frontier dynamic programming, dominance pruning, graph flows, greedy/exchange, algebraic transforms, streaming or parameterized branching when their actual structural assumptions hold. Show why the recurrence is complete or the exchange preserves feasibility. If the state space is exponential in a parameter, name that parameter and its relation to input size. Do not treat a fast small run as a polynomial guarantee.
- For approximation, state the feasible comparator, ratio or additive error, sign assumptions, random guarantee and actual certificate. A relaxation bound with a feasible witness can certify a gap without proving optimality. Use Optimization & Duality Certificates when its scoped mathematical program is the missing step.

## Reductions and lower bounds

Bind source and target problem families and reduction direction. Map a source instance to a target instance, prove both decision implications (or the declared optimization/approximation relation), bound construction and solution-recovery costs, and actually decode a target witness when needed. A solution-preserving forward map alone does not prove equivalence; an algorithm for the source does not thereby solve the target. Transferring NP-hardness also needs the admitted hardness premise and a polynomial encoding; NP-completeness requires membership. Read [proof patterns](references/complexity-patterns.md).

For lower bounds choose the actual model: decision tree leaf count, adversary preserving indistinguishable completions, reduction, one-way communication, memory-state distinguishability, or a justified information bound. Construct the family or adversary and show why every correct algorithm in the declared class must distinguish it. Do not use a comparison lower bound to rule out counting/radix methods, or a deterministic bound to claim a randomized lower bound. Keep time, space, query, communication and precision lower bounds separate. For residual predictive state construction from observations use Active Behavior Model Learning; for communication channel codes use Classical Information & Coding Design; for target-specific sensing use FSDP Observability Design. Reuse rather than duplicate those solvers.

## Executable bounded operations

Run `python -B scripts/algorithmic.py examples/frontier.json` for exact maximum-weight independent set along a supplied vertex order; `examples/cnf.json` for the constructive CNF-to-independent-set reduction and witness decoding; `examples/comparison.json` for exact comparison decision-tree lower bounds. The helper uses only standard-library exact integers. Read the [input and proof contract](references/algorithm-contracts.md). A cap produces an explicit unresolved status, not a proof of infeasibility. These modes do not solve arbitrary NP-hard problems efficiently, prove a new complexity-class separation, or infer a computational model from timings.

## Deliver

Return the algorithm or scoped obstruction, a witness/recovery map, correctness argument, complexity under named model/parameters, alternatives or adverse inputs, and actual tests. If the question is only performance of an existing implementation use Performance Optimization; if finite candidate grammar discovery is central use Constraint-Guided Constructive Synthesis; if a reusable abstraction/lifting theorem is the target use Certified Generative Observer. Use one primary owner and a complementary specialist only for a distinct unresolved operation. Separate mathematical proof, finite verification, executable candidate and measured scaling.

## Optional finite witness and evidence certificates

When a complete finite candidate relation must preserve attaining witnesses across receiving questions or revisions, use [query-relative witness frontiers](references/query-relative-witness-frontiers.md) and its optional portfolio/revision helpers. For integer box-and-sum squared distances and retrospective shared minimum-read certificates use [aggregate evidence certificates](references/aggregate-evidence-certificates.md). Establish query/preference semantics, complete menu, sound bounds and the cost/access contract; retain reentry for excluded witnesses. Do not treat deferred challengers as infeasible, exact identities as merely values, or retrospective certificates as online policies. Prefer direct adequate enumeration or retrieval; compare all preparation and verification costs. Route property-only targets to Target-First Inference.


## Optional two-width future-preserving allocation
When finite independent residual bins must accept an irrevocable arrival while preserving every feasible future multiset of two fixed positive widths, compare prefix slot losses. A shorter eligible bin wins if it has a strictly cheaper common prefix; otherwise the longer bin wins. The exchange theorem lifts through Minkowski sums to any finite number of bins, and exact rational instances use a Euclidean floor-sum selector, not capacity enumeration. Read [two-width preservation](references/two-width-preservation.md) and optionally run `python -B scripts/two_width.py examples/two-width.json`. The proof covers exact real widths, the helper only rational inputs. Preserve the three-width counterexample, zero-kerf/independent-bin conditions and distinction between model feasibility and physical fit. Do not replace existing frontier, reduction or witness tools; no mandatory allocation abstraction.


## Optional divisible-width-chain preservation (v1.3)
For independent residual bins and an arbitrary finite chain of positive widths with each adjacent ratio an integer, the aggregate floor-slot vector is an exact simultaneous demand-feasibility interface. For an arriving width, lower-level slot losses are fixed, and higher-level losses form nested prefixes of ones. Select an eligible bin minimizing that prefix length; its successor dominates every alternative and preserves every feasible future demand. Read [divisible-width preservation](references/divisible-width-preservation.md) and optionally run `python -B scripts/divisible_widths.py examples/divisible-widths.json`. Preserve the arbitrary-two-width theorem, nonchain three-width obstruction, zero-kerf and independent-bin conditions. The proof permits exact real scaled chains; the helper is rational only. Do not infer actual physical fit or generalize to incompatible or coupled bins.


## Optional common-scalar deterministic winner frontier (v1.4)
When a complete fixed finite feasible menu has exact affine costs on one shared scalar and several receiving intervals need deterministic minimizer identities or their known properties, use [common-scalar winner frontier](references/common-scalar-winner-frontier.md). Retain point-only tie winners and independently bind the complete menu, evaluator, labels and domain before reuse. Restrict only within the verified interval; use direct argmin or direct pairwise inequalities when sufficient. A containing interval is an outer cover for a smaller actual feasible set. No general coupled-variable solver, variable feasible-menu assumption, mandatory Skill stack or time/benefit claim. Route target sufficiency to Target-First Inference.
