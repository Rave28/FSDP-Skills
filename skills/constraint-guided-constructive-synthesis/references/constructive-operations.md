# Constructive operations: from rejection to invention

## Specification rather than answer imitation

Let G be a set of permitted constructors and P(f,w) the property on an admissible world/case w. Synthesis seeks f in G with P for all w, not necessarily an expression agreeing with a chosen example solution. A relational constraint may concern f(w1), f(w2) and f(w3) jointly. For instance, translation invariance requires f(x+s,y+s)-f(x,y)=0 rather than any specified number at either input. If a check only states a necessary condition, candidates passing it remain hypotheses until sufficiency is established. For a partial oracle, seek a construction and a separately justified stronger condition; do not elevate partial acceptance to correct behavior.

## Counterexample as an operation

If f violates P on w*, every valid f' must satisfy P(f',w*). Keep that constraint, including coupled observations, domain and reference identity. It excludes f without excluding a valid solution. A list of failed programs alone carries less reusable information than the relation that excludes them. Example: a candidate returning one of three sensor values fails when that value lies outside the other two. The repair obligation is to lie inside each possible honest pair interval, not to always choose a particular sensor or a memorized number.

If P implies a stronger general relation R, derive it and use R as a sound pruning rule. Otherwise R can guide exploration but must not remove candidates conclusively. In the sensor example, all pair interval requirements imply the order-statistic interval in worked-cases.md. The stronger formula is a derived construction, not a fitted pattern. Try deriving a missing term by inspecting a failed equality's residual and solving the required correction subject to preserved constraints. When a family of failures depends on the same nuisance or regime, construct a symbolic condition that describes the family. Do not conflate necessary and sufficient conditions.

## Search for generators and keep useful diversity

For problems involving many instances, consider a reusable algorithm skeleton or parameterized construction with a small open part (selection rule, invariant, correction term, update or representation). Search that part, not a large table of independent answers. If a candidate solves one instance but breaks on another, transfer the failure to the open part. Preserve constraints across both instances. Keep distinct promising mechanisms where they offer different properties. If using stochastic or evolutionary search, separate proposed candidates, actually evaluated candidates, true verified properties and scores. Do not claim independent reasoning from several roles played in one response. A larger search budget is not evidence of a better method by itself.

## Semantic compression and its scope

For pure deterministic total operators, two expressions with the same values on the current finite rows may be substituted in larger expressions on those rows. Keeping a smallest representative is valid for additive tree-node cost on that row set. This is NOT symbolic equality on all inputs. Example: x and y both give 0 at (0,0), so they may be grouped temporarily. A new row (0,1) splits them; discarding y forever can lose a valid minimum solution. Rebuild the quotient, keep a recoverable representation of all relevant alternatives, or prove global equivalence before permanent merging. With side effects, branching availability, nonlocal resource sharing or partial operations, output equality may not preserve legality; use the actual congruence and cost model.

## Exhaustion, proof, or expansion

- A concrete witness plus complete verification supplies existence in the declared scope. A bounded minimum needs a lower-bound certificate or exhaustive smaller search in that same space.
- No solution in an explicitly exhausted finite grammar and cost bound does not prove no solution with bigger expressions, reusable DAGs, different constants, a different grammar or more information.
- Failure on a necessary subset of the original constraints is sufficient to refute the bounded space, provided search really exhausted it. Timeout, resource cap, unsupported operation and a missing oracle are UNKNOWN.
- If the target cannot be expressed, distinguish a mathematical obstruction (invariant of every allowed operation), finite grammar exhaustion, and lack of search progress. Change only an adjustable premise or add a justified primitive. If the target needs observations not accessible to the constructed object, repair the observation boundary rather than allow hidden truth as input.
- When finite tests suggest a general law, seek a lifting map (e.g. threshold homomorphism, induction, symmetry, dimensional constraint). Prove why the map preserves the required relation and covers the domain; record countercases outside it. Preserve distinct exact finite and universal results.

For data-driven equation discovery, fit parameters only after defining a candidate structure, units and evaluation target. Use independent regimes or a supported generalization argument; a best-fitting equation is not automatically the true causal law. Do not reuse protected benchmark solutions as search feedback. Real-world feasibility, resource permission and field verification remain separate.
