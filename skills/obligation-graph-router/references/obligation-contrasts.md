# Obligation graph design contrasts (not executed evaluations)

## An admissible OR route

Target G has a proof by route R1 (`A AND B`) or an independent route R2 (`C`). If A is supported, B unresolved and C supported **with an admissible argument**, G is supported through R2. This says nothing about whether route R2's source actually proves C; the domain specialist must establish that.

## An invalid shortcut

Target G requires `AUTHORIZATION AND TECHNICAL_VALIDITY`. An available alternate technical implementation may satisfy technical validity, but does not replace authorization. The `OR` edge must not be fabricated across non-substitutable obligations.

## An unresolved cut

If a target depends on a cyclic proof dependency, mark `DEPENDENCY_CYCLE`; do not mark all members supported because they cite each other. No globally minimum blocker set is claimed without exact analysis of the declared graph.
