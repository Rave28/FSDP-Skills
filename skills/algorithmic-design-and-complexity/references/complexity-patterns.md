# Constructive proof patterns

## Choose the right cost object

If a state compression changes a recurrence, prove equality of feasible continuation families and objective increments before claiming a speedup. A sufficient interface need not be minimal. A row-space or predictive quotient can reduce state information without reducing arithmetic work. Distinguish bounded graph width from a promise of low width under an order you have actually computed. Measure structural parameter and state counts separately. For numeric pseudo-polynomial algorithms include magnitude versus bit length; e.g. a dynamic program indexed by capacity C is polynomial in C, not automatically in log C.

## Reduction directions

A reduces to B: a B-solver yields an A-solver with the stated overhead; hardness of A can transfer to B. Show positive and negative cases. For approximation, affine objective changes may destroy multiplicative ratios, so transfer the exact guarantee rather than a label. In witness construction, demonstrate how to recover a feasible source witness, not just the same optimum. If a reduction changes input encoding exponentially it does not establish polynomial-time hardness.

## Lower-bound constructions

- Leaf counting: identify a set of distinct required outputs; each reachable leaf must determine one. A branching factor bound yields a depth lower bound. Count only valid input families and specify query branching. Sorting example is in the helper.
- Adversary: maintain a nonempty family consistent with each answer. To force more queries, keep at least two completions requiring different correct outputs until the bound. Do not choose incompatible replies across time. Adversarial answers must fit one admitted input by the end.
- Memory: at a fixed processing cut, exhibit prefixes such that every pair has a common suffix producing different outputs; deterministic exact one-pass state must distinguish them. For equality of two n-bit strings arriving first whole x then whole y, all 2^n first halves are pairwise distinct: append y=x, true for one prefix and false for another. At least n bits at that cut, matching storing x (ignoring control/position overhead). This says nothing about approximate randomized fingerprints or different arrival order. Use Active Behavior Model Learning for unknown-system experiments and Classical Information & Coding Design for noisy communication constructions.
- Hardness: use a correct established hard problem premise, explicit reduction, encoding bound, membership if claiming completeness. An exact exponential algorithm is compatible with hardness; inability to find a faster algorithm is not hardness evidence.
- Approximation: for a weighted minimization, prove a feasible witness U and valid lower bound L; report U-L, or U/L only for L>0. A heuristic solution with smaller observed objective need not be better in every instance.

These are standard algorithmic proof methods; the helper is a scoped constructive demonstration, not a novelty claim. The reference develops its own proofs, no external execution or proof assistant is assumed.
