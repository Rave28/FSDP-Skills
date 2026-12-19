---
name: optimization-duality-certificates
description: 'Plain language: find the best possible allocation or plan and prove that no better solution exists. Construct optimization models and globally valid optimality, infeasibility or suboptimality certificates using primal-dual relations, separating inequalities, relaxation, decomposition and exact witnesses. Use when an optimization claim requires an actual attainable optimum, a meaningful lower or upper bound, a shadow-price interpretation, a feasibility alternative, or a certified gap. Covers continuous and discrete mathematical programming with explicit model boundaries. Not routine solver invocation, ranking already specified alternatives, policy-specific dynamic control alone, or unsupported optimality from a numerical status.'
---

# Optimization & Duality Certificates v1.0.1-local

Start with the exact objective, variables, units, feasible set, integrality, constraints and uncertainty semantics. Choose a directly solvable formulation or a relaxation with an explicit mapping. Do not invent scalar weights for genuinely different objectives, or replace a hard constraint with a penalty without showing equivalence. Keep minimization/maximization and bound orientation explicit.

## Construct a certificate rather than only an optimizer output

- For linear inequalities Ax<=b and a maximization c^T x, construct a feasible x and nonnegative multipliers y with A^T y=c. Weak duality gives c^T x<=b^T y; equality certifies the global optimum. For infeasibility seek y>=0, A^T y=0, b^T y<0. An unbounded objective requires a feasible base and a recession direction (not only a solver failure). For minimization negate the objective and reverse the final bound.
- For convex nonlinear or conic problems derive a dual/Lagrangian lower or upper bound under the declared domain; verify primal and dual feasibility and, where claiming equality, appropriate sufficiency/duality assumptions. KKT stationarity alone is not a global certificate in a nonconvex problem. Preserve domain and constraint qualification; use a feasible witness and interval-validated dual residuals if numerical precision matters.
- For integer or nonconvex optimization, combine valid relaxation bounds with exact feasible witnesses. Use cuts justified for the original model, and a covering branch partition for global exclusion. Do not round fractional witnesses into feasible ones without verification. Report an absolute objective gap, or a relative gap only with a meaningful nonzero scale. Multiple feasible optima or Pareto trade-offs can be complementary.
- Use dual multipliers to explain active limits, sensitivity and a potential design change only in their actual scope. A multiplier at one optimal basis is not a globally valid marginal response; degeneracy and active-set transitions can change it. For uncertainty and robust policies preserve common-world coupling and nonanticipation; use Robust Intervention Designer for that distinct transformation.

## Exact bounded LP helper

Read [primal-dual certificate contract](references/certificate-contract.md). Run `python -B scripts/exact_lp.py examples/allocation.json` (SymPy). It enumerates vertices of a small bounded rational continuous polyhedron and produces a matching exact dual certificate or Farkas contradiction. A separate `verify` mode checks a submitted certificate directly without repeating optimization. Supports 1..4 variables and explicit finite box bounds, at most 24 inequalities and bounded enumeration. Does not solve general large LPs, unbounded programs, integer or nonlinear programs. Do not silently add artificial bounds to an unbounded problem and certify the original. The helper rejects unsupported top-level model fields (including integrality and extra constraints) in solve and verify modes instead of silently solving a different model.

Return actual feasible witnesses, certificate with exact sign/orientation, objective/bound/gap, and limitations. Use Collective Constraint Feasibility for domain-specific assignment and shared-resource obstruction, Constraint-Guided Constructive Synthesis for grammar-based construction, Computational Numerical Discovery for rigorous nonlinear enclosures, and Multi-Objective Decision Lens for genuinely noncommensurable alternatives when needed.

## Composes with

Verify primal/dual equality independently before reporting; compose with `algebraic-proof-certificates` when the certificate is polynomial rather than linear.
