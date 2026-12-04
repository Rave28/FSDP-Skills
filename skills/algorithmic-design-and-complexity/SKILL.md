---
name: algorithmic-design-and-complexity
description: Construct algorithms and their resource/correctness arguments when the computational model, decomposition, parameter dependence, reductions, adversary lower bounds or approximation guarantees change the answer. Use for new algorithm design, exploiting structural width or sparsity, deriving recurrence invariants, mapping solutions between problems, proving scoped complexity bounds or identifying the cost of information, memory or computation. Distinguish a finite optimization result, asymptotic guarantee, model-specific lower bound, implementation performance and unproved hardness. Not routine coding, profiling, generic constraint synthesis, or solving a declared optimization model without an algorithmic question.
---

# Algorithmic Design & Complexity v1.1-local — HXSK finite witness and evidence certificates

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
