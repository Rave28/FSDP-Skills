---
name: formal-proof-meaning-auditor
description: 'Plain language: check whether a Lean, Coq or other formal proof really proves the theorem I intended, not a weaker statement. Audit whether a formally checked or claimed mathematical proof establishes the researcher''s intended theorem rather than only a changed, weaker, vacuous, or differently axiomatized statement. Use when the user provides an intended theorem and a Lean/Coq/Isabelle/SMT proof, formal specification, proof-assistant acceptance claim, or mathematical formalization and asks what it actually proves. Produce a scoped statement-to-intent entailment ledger with explicit countermodels and axiom dependencies. Do not trigger for ordinary proof invention, generic source conversion, routine code debugging, or independent scientific refereeing without a formal-versus-intended claim mismatch.'
---

# Formal Proof Meaning Auditor

## Owned outcome

Determine what the **formal theorem actually asserts**, what proof acceptance (if observed) establishes **relative to its context**, and whether that assertion supports the **original intended claim**. Produce an inspectable meaning-and-entailment bridge; do not equate a green proof assistant check with the intended theorem's truth in the researcher's intended models.

This is an audit of **claim identity**, not a replacement for the proof assistant's kernel, a general theorem prover, a new scientific hypothesis, or a manuscript peer reviewer.

## Input contract

Obtain (a) the researcher's original claim and its source/version, (b) the exact formal theorem statement, definitions and relevant imports/assumptions or axioms, (c) actual proof/checker evidence, version and command if supplied, and (d) intended model class and allowed formalization changes. Read source originals when available. If the original intent, formal code or checker run is inaccessible, label that exact part `NOT_INSPECTED` or `SOURCE_REPORTED`; do not reconstruct missing proof contents or infer intent from theorem names.

## Audit operation

1. **Fix the two claims.** Write `I` for the intended theorem and `F` for the formal theorem. Extract their exact quantifiers, domains, typing, hypotheses, parameter dependencies, orientation of implication/equivalence, strict inequalities, exceptional cases, time/measure conventions and existential witnesses. Preserve alternate readings if the natural-language claim is ambiguous; do not silently choose one.
2. **Recover the formal context.** Record definitional expansions and notation, imported assumptions/axioms, classical or choice assumptions if material, consistency/trust assumptions and unresolved holes or external solver/oracle steps where visible. Distinguish *checked proof* from *proof run claimed in a document*, *partial file*, *admitted axiom*, *tactic output* and *unverified code*. A proof of `A -> F` or a theorem under context `A` is not an unconditional result.
3. **Compare both directions carefully.** Ask separately whether `A and F => I` under an explicit source-to-formal model/term map, and whether `I => F`. Use exact derivation if possible. If neither implication is established, look for a **valid original-model counterexample** to the unsupported direction, or mark it unresolved. Do not use an unproved solver assertion to declare equivalence. A formally stronger result can establish an intended weaker one only after a verified bridge in the intended class.
4. **Challenge semantic failure modes selectively.** Check missing or added hypotheses, switched `forall/exists`, narrowed finite domains, changed definitions, vacuous antecedents, implicit typeclasses, hidden axioms, an excluded boundary case and representation maps that discard relevant structure. When necessary, construct a minimal example where `F` holds but `I` fails. Read [contrast cases](references/contrast-cases.md) only when a mismatch is plausible.
5. **Preserve proof status and consequence separately.** An accepted theorem may be correctly proved relative to its axioms even when the intended claim is false. A mismatch does not itself show the checker is unsound. Record valid restricted results and the smallest correct fix: change the claim, repair the formal statement, prove a missing bridge, recover source, or hold pending author clarification. Never modify a protected proof, repository, frozen study or published manuscript without separately authorized scope.
6. **Report with calibrated status.** For each source claim, return `INTENDED_CLAIM`, `FORMAL_CLAIM`, `CONTEXT_AND_AXIOMS`, `CHECK_EVIDENCE`, `ENTAILMENT_TO_INTENT`, `REVERSE_ENTAILMENT`, `COUNTERMODEL_OR_BRIDGE`, `MATERIAL_DELTA`, `SURVIVING_RESULT`, and one `NEXT_EXACT_STEP`. Use `MATCH_SUPPORTED_IN_SCOPE`, `FORMAL_WEAKER_THAN_INTENT`, `FORMAL_STRONGER_THAN_INTENT`, `INCOMPARABLE`, `DEPENDENCY_UNRESOLVED`, or `SOURCE_UNAVAILABLE`. A label is a scoped **audit judgment**, not external mathematical certification.

For consequential multi-claim cases use [statement bridge contract](references/statement-bridge-contract.md); for overlapping owner questions use [routing cases](references/routing-cases.md). Keep straightforward cases concise.

## Exact ownership boundary

- A one-source format/translation fidelity check without a formal proof -> `semantic-transformation-integrity`.
- A proof validity, novelty, physical theory, or full manuscript critique without formal-intent conflict -> `independent-scientific-advisor-reviewer` or the relevant domain proof owner.
- Derive a reusable lemma/representation with several new consequences -> `certified-generative-observer`; it does not establish that an unrelated formal theorem matches an author's intended statement.
- Check toolchain installation, compiler errors or current prover APIs -> applicable coding/debugging and documentation owners, not this semantic audit.
- Recheck an entire acceptance program or release -> `acceptance-evidence-trace`, not this one theorem-identity ledger.

**Nontrigger:** If a direct human-readable proof already proves the exact user question and no formal statement is being compared, give or review that proof directly. No forced extra audit. FSDP original 00-04, M1/v8, frozen controls and protected answers remain untouched. A static skill package and an example countermodel do not demonstrate improved GPT reasoning or independent validation.
