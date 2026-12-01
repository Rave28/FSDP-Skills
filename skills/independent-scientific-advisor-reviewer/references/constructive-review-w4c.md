# Constructive scientific review — W4c

Load for a consequential defect, a statement/implementation mismatch, ambiguous physical realization, or a repair whose scope matters. Do not require a defect or a new theorem from every review. This reference is design guidance; its examples are analytical illustrations, not behavioral trials or new empirical results.

## Preserve the exact object being reviewed

Distinguish the original intended claim I in its original model class, the actual established proposition P (with premises A), any implemented quantity C, and the advertised interpretation Q. Record only the arrows on which the conclusion depends. Ask which assumptions are hard constraints and which are conditional choices. Establish a valid model/term map before claiming entailment. Check whether the intended premises imply A, and whether P implies I or Q on the corresponding domain. A theorem in a narrower domain, under an extra axiom, or with a different quantifier need not prove I. An absent premise is not by itself a counterexample. A vacuous theorem may be valid and uninformative.

For an actual proof-assistant claim, inspect the statement, definitions, context/axioms and evidence of checker acceptance; do not infer acceptance from the existence of a file. Use Formal Proof Meaning Auditor for a distinct formal-intent bridge when needed. If the concern is only ordinary proof validity, resolve it here.

Example: the formally established proposition `forall real x, x != 0 implies x^2 > 0` does not entail `forall real x, x^2 > 0`; x=0 refutes the intended strict claim. Preserve the nonzero-domain result and derive the corrected universal theorem `x^2 >= 0`, with equality precisely at zero. A valid formal proof need not be defective just because the advertised statement is broader.

## Repair an inference, not its wording

Identify the failing implication and preserve unaffected premises/results. Where useful, construct one or more different repairs: a proved restricted domain, an independently justified missing assumption, a corrected quantifier, a different representation, a sharp bound in place of equality, or a modified mechanism. Do not assert a repair is minimal without specifying and checking the relevant order or class. A conditional repair is not evidence that its added premise is physically true.

Example: |e_t| <= epsilon for t=1,...,T does not imply |sum e_t| <= epsilon for all T. The admissible constant sequence e_t=epsilon gives T*epsilon; the triangle inequality shows the upper bound T*epsilon is sharp. If a distinct, justified model has e_t=b_t-b_(t-1) with |b_t|<=epsilon, the sum telescopes to b_T-b_0 and is bounded by 2*epsilon. The latter is an additional structural hypothesis, not a correction that follows from the original pointwise bound. If b_0=0, the bound becomes epsilon. This yields an alternative measurement/calibration question: are deviations persistent increments of one bounded offset or arbitrary bounded errors? Preserve both the original sharp bound and the new conditional result.

For several proof routes with different prerequisites, represent the relevant AND/OR obligations. A failed route need not refute the target. A valid witness must satisfy all original assumptions simultaneously. When an actual changed premise affects other claims, trace only the affected dependencies. Use the obligation or assumption-change specialist for a genuine residual dependency; otherwise derive directly.

## Challenge joint physical realizability and shared premises

Two individually plausible marginals may not coexist under a stated joint constraint. Preserve state positivity/normalization, common latent variables, common preparation, causal dynamics, resource identities and measurement context. A valid joint countermodel is stronger than an arbitrary product of separately admissible values. Distinguish model existence from preparation and measurement feasibility.

Example: binary X,Y with both marginal probabilities of 1 equal to 1/2 have compatible joint mass p=P(X=1,Y=1) in [0,1/2]. The other masses are 1/2-p, 1/2-p, p, so every p in that interval is feasible in the unconstrained binary model. P(X=Y)=2p ranges from 0 to 1. Equal marginals alone establish neither equality nor independence. A physical model may restrict p; use that model's admissible joint set before carrying the bound over. The same distributions can answer one target exactly (e.g., E[X+Y]=1) while leaving another unidentified.

If several computations agree, ask whether they share the model, data, generator, calibration, oracle or decisive premise. Agreement can be meaningful within that premise but not evidence that the premise is true. Change one disputed premise in a rival admissible model and derive a separating prediction when warranted. A new model outside the original theorem's domain tests scope or transfer, not the original proof. Independent implementations reduce particular shared implementation errors; new observations, when required, are a separate evidence class.

## Recover research value without manufacturing novelty

After a real defect, inspect whether an unaffected lemma, obstruction, limiting case, conditional guarantee or alternate physical interpretation answers a different meaningful question. Develop the consequence rather than merely recommend more research. Distinguish deriving an alternative from choosing among empirically equivalent interpretations; equations alone cannot establish which real mechanism is operative. A correct known theorem can still be useful. Preserve a valid direct answer without forcing further construction.

For a consequential handoff, use the pinned semantic interoperability reference linked by the entrypoint. Accept only a property established under premises appropriate to the receiving problem. For field claims, identify feasible measurement/preparation, noise, calibration and external evidence; a symbolic proof, finite check or replay cannot supply those observations. A constructive repair does not authorize edits to original evidence, claim publication or experiments.
