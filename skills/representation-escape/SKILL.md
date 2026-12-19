---
name: representation-escape
description: 'Plain language: invent a genuinely new way to represent or operate on a problem when current concepts cannot express it. Develop a genuinely new admissible representation, primitive, observable or operation when an existing scientific, mathematical or engineering language cannot express a consequential goal. Use for expressivity limits, impossible-with-current-operators constructions, invariant-breaking design, and representation escape (كسر حدود التمثيل / ابتكار عملية جديدة). Check a real obstruction, construct a witness under changed assumptions, and preserve validity boundaries. Do not trigger for routine factual lookup, an already adequate direct solution, or a merely cosmetic renaming of known operations.'
---

# Representation Escape — v1.2 invariant readout synthesis (preserves v1.1)

## Intended contribution

Turn a **specific expressive obstruction** into a useful new construction or scientific question. Do not treat changing vocabulary as inventing a mechanism. This is an optional creativity operation, not a mandatory stage or a demonstrated boost to GPT's creativity.

## Work on the consequential target

1. Identify the actual desired property, allowed objects, primitive operations, constraints and the current language of constructions or measurements. Prefer a direct solution when one exists.
2. Try to find an expressivity obstruction: a property preserved by every composition of current primitives but violated by the target. Distinguish **proved impossibility**, **finite/exact grammar exhaustion**, and **speculative bottleneck**.
3. Propose a smallest *admissible* change: new primitive, observable, action, representation or lawful relaxation. Define input/output semantics rather than just a new name. Consider a different mechanism if the change violates constraints.
4. Construct at least one witness or conditional consequence under the changed language when feasible. Compare the old and new expressive abilities on the **same target and assumptions**. A new grammar is not automatically useful or physically implementable.
5. Challenge it with an adverse case: old grammar was already sufficient; target remains impossible; primitive cannot be prepared/measured; or the new representation changes the problem. Preserve whichever useful boundary or question survives.
6. Report the concrete capability, scope of validation, failure condition and a useful next question. Keep unresolved but promising mechanisms as hypotheses. Do not claim global novelty or model uplift without evidence.

When independent parameter choices cannot express the complete jointly valid family, construct conditioned choices or a coupled decoder that preserves the actual constraints. Distinguish soundness, coverage, and valid transitions; use [feasible-family construction](references/transfer-and-evidence.md#generate-the-feasible-family-instead-of-shrinking-independent-controls) selectively.

## Exact toy helper, only if applicable

`python scripts/boolean_closure.py --operators and,or --target xor --json`

This enumerates the **exact two-input Boolean truth-table closure** of the declared grammar with leaves `{x,y}` and permitted gates `and`, `or`, `not`, `xor`. It can certify that XOR is outside the `AND/OR` grammar and exhibit a witness once `NOT` becomes permitted. It cannot certify expressive limits for physical sensors, infinite systems, numerical dynamics, human language or unmodeled primitives.

Read [finite Boolean example and counterexamples](references/finite-boolean-example.md) for its proof and scope. Read [transfer and evidence boundaries](references/transfer-and-evidence.md) when a cross-domain analogy or an originality claim matters.

## Boundaries

- Skip the method if the target is directly solvable and no relevant expressive gap exists (`DIRECT_NONTRIGGER`).
- Do not interpret a computable formula as a physically available sensor, actuator or intervention.
- Do not confuse candidate novelty with semantic novelty, formal expressivity with epistemic identifiability, or a changed target with a solved original target.
- Preserve project-specific access, safety, scientific-source and release-authority rules. Do not import private project internals into this general skill.
- Local symbolic/finite checks validate only their declared model, not an independently demonstrated improvement in the model using this Skill.

## Optional exact class-invariant readout synthesis

When a finite admitted world list supplies jointly defined primitive readings and a target category, and the desired new readout must be constant within each category while separating different categories, search the unrestricted linear coefficient grammar. Annihilate every within-category difference; if a cross-category difference lies in that span, no such linear readout exists. Otherwise combine nullspace basis directions to avoid all pairwise collisions at once, rather than testing basis vectors alone. Use [class-invariant readout synthesis](references/invariant-readout-synthesis.md) and `python -B scripts/invariant_readout.py --input input.json`. Distinguish a raw primitive alias (no deterministic postprocessing of those primitives can distinguish the pair) from a failure of the stricter linear-invariant requirement (a nonlinear or nuisance-varying representation may still work). A direct decoder remains eligible; a computed combination is not an independently available physical measurement or a noise guarantee. Do not impose invariance when ordinary target identification is sufficient.
