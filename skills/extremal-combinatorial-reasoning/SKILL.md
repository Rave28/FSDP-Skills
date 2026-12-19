---
name: extremal-combinatorial-reasoning
description: 'Plain language: find the largest or smallest possible arrangement of sets or graphs that avoids a forbidden pattern, with proof. Construct sharp extremal bounds, realizability obstructions and extremal or near-extremal structures for finite set systems, graphs and forbidden configurations when shadows, compression, double counting, incidence or local-to-global combinatorial constraints change what is attainable. Use for extremal combinatorics including antichains, intersection families and exact profile feasibility. Distinguish upper bound, witness attaining it, relaxation feasibility, equality classification and stability. Not routine graph search, generic LP/solver invocation, graph-flow or spectral questions alone, or declaring a general theorem from enumerated small cases.'
---

# Extremal Combinatorial Reasoning v1.0-local

Specify universe, object family, forbidden configurations, size parameter, objective, symmetry and whether a bound, equality structure, stability or exact attainable profile is sought. Do not collapse structure into counts without a realizability check.

## Find the structural constraint

- Compare double counting, random chains/averaging, compression/shifting, shadows, forbidden-pattern decomposition and induction. Choose a method whose preserved properties match the objective. A compression may preserve cardinality but not the extra property being optimized; justify the map or do not use it.
- Separate aggregate necessary inequalities from existence. When a desired level profile or degree vector passes a relaxed bound, construct a family or identify an actual forced shadow, overlap or obstruction. For a sharp bound provide a witness, including small exceptional cases. For equality or near equality track exactly where slack appears. See [extremal witnesses](references/extremal-witnesses.md).
- For bounded enumeration use it to find/check a conjecture, not as proof for all n. Retain different extremizers when the objective ties. Do not infer a stability theorem simply because equality cases are known.

## Return

Give the sharp or best proved bound, construction/obstruction, assumptions, equality/stability scope and meaningful negative case. `python -B scripts/extremal_witnesses.py` handles singleton/k-level antichain profiles and pairwise-intersecting edge families. Use Algorithmic Design & Complexity for resource guarantees, Optimization & Duality Certificates for a specified optimization relaxation, and Constraint-Guided Constructive Synthesis for arbitrary bounded grammar search. Use direct combinatorial reasoning when sufficient. No generic extremal theorem prover.
