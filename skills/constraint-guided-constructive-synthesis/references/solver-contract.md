# Bounded finite expression synthesizer

## Input

Use `python -B scripts/synthesize.py input.json` from the Skill folder, or pass JSON on stdin. Python 3.10+ standard library; no network, eval, subprocess or remote dependency. Inputs use exact integers (not floats or booleans). JSON duplicate keys are rejected. The model is the following closed schema:

```json
{
  "variables": ["x", "y"],
  "constants": [0, 1],
  "operators": ["add", "sub", "min", "max", "neg", "abs"],
  "rows": [{"id":"p","values":[0,0]}, {"id":"q","values":[1,1]}],
  "constraints": [{"id":"equal","terms":{"p":1,"q":-1},"lower":0,"upper":0}],
  "initial_constraints": [],
  "max_nodes": 5,
  "max_attempts": 100000
}
```

Variables and constants are leaves. Operators are pure total integer functions with fixed arities: min,max,add,sub binary; neg,abs unary. One occurrence of a leaf or operator counts as one tree node; a repeated subtree costs again. There is no sharing, variable binding, loop, comparison branch, division, overflow or other operation. The AST is returned as nested arrays, with leaves `["var","x"]` or `["const",0]`; do not execute the display formula as code. The finite rows are explicit, not a sampled proxy for an implicit universal domain. For each constraint, `terms` maps a row ID to a nonzero integer coefficient; the inclusive bounds constrain the weighted sum of f on those rows. A null lower or upper means unbounded on that side; at least one bound is required. Equal bounds express equality; constraints can relate many rows. Every constraint is a hard requirement, not a score. Provide complete necessary relations or state the limited scope explicitly; no hidden evaluator is inferred.

Limits: 1..6 variables, 0..12 constants, 1..64 rows, 1..512 constraints, IDs matching ASCII letter/underscore then up to 63 letters/digits/underscore/hyphen, integer row values and constants in [-1000,1000], coefficients nonzero within [-1000,1000], bounds within +/-10^9, 1..15 tree nodes, 1..500000 total candidate attempts and 20000 stored distinct signatures per round; 2 MiB CLI input. Operators can be empty. Initial constraints must be a subset of the full fixed specification, including possibly none. These are operational limits rather than scientific premises. No arbitrary executable predicate is accepted. Input errors are nonzero CLI status; runtime or input failure supplies no mathematical claim.

## Algorithm and exactness

At a round, take every row referenced by the active constraints. An expression has a signature of its evaluations on these rows. Enumerate leaves and operator applications in increasing tree-node count. Store at most one smallest representative per signature. In this grammar every operator is a deterministic total function of its operands. If a child is replaced by an equivalent child on all active rows, the parent's signature is preserved. Induct on expression tree size: every attainable signature of a term of size at most k can be obtained from representatives of its children with no larger sizes. Thus, if search completes through k, every such signature is represented unless a satisfying expression has already been returned. A satisfying expression returned at the first feasible size is minimum for the active constraints. The proof relies on substitutability and additive tree-node cost; it does not apply unchanged to context-sensitive or shared-DAG cost, resource-coupled or partial operators.

Evaluate the candidate on all declared rows and check every constraint. If one fails, add that exact constraint to the active set and REBUILD the signature space. This is necessary because adding a row can split a former equivalence class. With no resource limits, at most the number of inactive constraints can be added before the next success or exhaustion: an active constraint cannot fail on a returned candidate. The full specification is a subset of the active feasible candidates at each round. Therefore a verified candidate is a minimum-node full solution; an exhausted active bounded grammar implies no full solution within the same bound. A capped search cannot certify either claim. This is a finite relational variant of enumerative counterexample-guided synthesis, not a new general SyGuS algorithm.

## Results

- `VERIFIED_FINITE`: expression AST and formula, minimum tree-node count for the submitted grammar/constraints, exact evaluation on all declared rows, number of constraints checked, total attempted nodes/combinations, round trace. A partial specification can admit wrong solutions relative to an unstated target. Additional infinite-domain claims require a separate proof.
- `NO_SOLUTION_WITHIN_BOUND`: active grammar exhausted through `max_nodes`; no feasible term exists under the supplied hard relations and bound. The trace reports which necessary subset was exhausted. This is not global impossibility or a machine-checkable proof certificate for unrelated solvers.
- `SEARCH_LIMIT`: candidate-attempt or signature-storage cap reached; do not treat as no solution, optimality or partial verification. Trace records completed rounds only.

The round trace contains the active constraint IDs, number of referenced rows, attempted combinations (including duplicate signatures), number of distinct signatures stored, and candidate AST/node count or exhaustion. Each failed candidate has one violated constraint ID with actual sum, limits, and involved row evaluations. The first violation in declaration order is chosen; it is not necessarily the most informative one. Use the trace to derive an analytical repair, not merely to increase a count of failed candidates. Rechecking a result with an independent direct enumerator is useful in small domains. No guarantee about a real system, empirical generalization, mathematical priority or model creativity is produced by this helper.
