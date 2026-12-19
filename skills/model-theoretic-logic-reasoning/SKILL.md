---
name: model-theoretic-logic-reasoning
description: 'Plain language: find a logical counterexample or model showing what a formal theory can and cannot express or prove. Construct model-theoretic witnesses, expressibility limits, interpretations and logical countermodels when signature, quantifier rank, domain size, satisfaction, compactness or elementary equivalence changes a mathematical conclusion. Use for finite/infinite first-order structures, Ehrenfeucht-Fraisse games, language-sensitive definability, and exact countermodels to claimed entailments. Distinguish semantic consequence, syntactic proof, rank-bounded equivalence, finite-only from unrestricted definability and formal kernel acceptance. Not routine propositional truth tables, linguistic interpretation, software SMT verification alone, generic argument analysis, or claiming that finite model search proves arbitrary first-order validity.'
---

# Model-Theoretic Logic Reasoning v1.0-local

Declare signature (including constants, functions, relations and equality), admissible model class, finite/nonempty restrictions, target sentence/property and quantifiers. Separate satisfaction in one structure, entailment from a theory, and definability on a class. Enlarging the signature can change expressibility.

## Construct separating or indistinguishable models

- For non-entailment give a model satisfying every premise and violating the conclusion. For satisfiability provide the relevant witness; inability to find a finite model is not general inconsistency. Use compactness only with the correct full class: it need not preserve finite-model restrictions.
- For first-order nondefinability construct models on opposite sides of the target property that agree up to arbitrary quantifier rank. Use an explicit back-and-forth/Ehrenfeucht-Fraisse strategy with a maintained invariant, covering selections in either structure, equality, constants and relations. For bounded finite games check every required move; a single partial isomorphism or one Spoiler path is insufficient. See [finite locality and EF witnesses](references/logic-witnesses.md).
- When interpreting one language in another, give the domain, equality quotient (if any), translated relation/function and semantic preservation argument; preserve quantifier range and distinguish definability with parameters from parameter-free definability. Do not transfer graph connectivity proofs to richer languages with transitive closure or order without checking the new expressive power.

## Verify and return

Return the witness/strategy, exact logic and class, proof of the claimed preservation or obstruction, and a boundary control. `python -B scripts/finite_ef.py` solves the exact bounded EF game for simple undirected graphs with equality and no constants (<=16 vertices per side, rank 0..3). It is not a general decision procedure and does not prove arbitrary-rank results. Use Formal Proof Meaning Auditor when comparing a supplied formal statement to intended meaning, and Formal Program Transformation for the semantics of a fixed executable grammar. Direct reasoning remains appropriate for ordinary logic.
