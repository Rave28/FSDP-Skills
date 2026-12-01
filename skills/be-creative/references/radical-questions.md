# Radical scientific question engineering

Do not imitate originality by combining unrelated nouns. Vary a *mathematical assumption, causal operation, representation or available measurement* and preserve enough structure to derive an explicit consequence.

## Six distinct question operators

1. **Reverse the inverse problem.** Instead of inferring parameters from measurements, ask which new observations can uniquely distinguish the same candidate mechanisms. Test identifiability or supply a pair of indistinguishable models.
2. **Exchange fundamental and emergent variables.** Treat an assumed primitive as inferred from an invariant; derive a consistency equation and check units and limits.
3. **Move the regime boundary.** Apply a known theorem or approximation near failure of its assumptions; derive whether the limit commutes with observation/coarse-graining. An unproved extension is not a paradox.
4. **Construct the anti-example first.** Search the smallest state, graph, PDE solution or data generating process that disproves the apparent rule. Ask what weaker statement survives and whether it is computationally useful.
5. **Change the information channel.** Ask what remains identifiable with missing variables, coarse observations, noisy samples or delayed signals; compare statistical sufficiency and robust error bounds.
6. **Algorithmic theorem search.** Represent a candidate as executable code or symbolic objects under a trustworthy checker, then vary structures and minimize counterexamples. Use only when the evaluator can actually discriminate truth from fluency.

## Bridge certificate (no exceptions for physics claims)

Record exact source theorem and quantifiers, original domain, target domain, mapping on objects/operations, invariants preserved, invariants NOT preserved, worked case, explicit counterexample attempt, and one discriminating prediction. In quantum physics, check complete positivity, trace, unitarity/no-signaling and tensor systems as appropriate. For gravity check covariance, conservation, hyperbolicity, causal limits, physical coupling and observations. If no map exists, write `ANALOGY ONLY`.

## Candidate conversion

For each direction produce:

- Question with variable/domain/quantifier (not only a catchy label).
- Established baseline and nearest prior art.
- Mechanism or new proof strategy in plain steps.
- An exact toy model, if possible, with at least one tractable result.
- A strongest null, decisive failure condition and a lower-cost check.
- Status: `SPECULATIVE`, `FORMULATED`, `MATHEMATICALLY ESTABLISHED under assumptions`, `COMPUTATIONALLY SUPPORTED on cases`, or `EMPIRICALLY SUPPORTED`. These statuses are not interchangeable.

Prioritize unexpected but *falsifiable* consequences. Failures should feed a narrower valid lemma or an impossibility result; do not invent an extra interaction to defend a disproved headline claim.

## Worked narrow example, not a novelty claim

Take a claim that a list of all pairwise correlations reconstructs a multivariate state. A parity/XOR distribution gives a smallest counterexample: pairwise independence may coexist with a nontrivial three-variable relation. The surviving question is: which additional measurements separate such states under a fixed noise model and sample budget? This is a classical information-theoretic problem, not a new discovery. It becomes a concrete research task only after the measurement class and estimator are specified.

## BC-4.1: let a result create a new research capability

Generate alternatives in the object being built, not merely in its description: a constructive algorithm rather than an example; an invariant rather than a fit; an identifiable observable rather than a hidden parameter; a minimal counterexample family rather than a rhetorical objection; or a measurement/checker that opens a previously blocked question. State the changed assumption explicitly when repairing a failed theory.

After each real result ask which previously unavailable test is now executable. Give the parent artifact, the exact dependency it removes and a worked check. Mark the edge proposed until that artifact works, and downstream-demonstrated only when the enabled test is executed. Preserve useful negative results and restricted lemmas as potential stepping stones; do not manufacture downstream success to justify sunk effort.

Before selecting an unfamiliar domain's theorem, identify its domain, quantifiers and preserved operations. A surprising analogy without a structure-preserving map remains a hypothesis generator, not a derivation. Consider practical needs, unrepresented measurements and social/institutional contexts as sources of questions, not as substitutes for physical evidence.

