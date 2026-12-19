---
name: semantic-transformation-integrity
description: 'Plain language: convert research, a model, or a document into another format without losing or changing its important meaning. Preserve consequential meaning when a user converts one source into a different representation, such as a scientific statement into executable specification, a model into structured data, a technical report into a contract, or a regulated document into another language or format. Use when the requested output needs an explicit source-to-target semantic anchor and loss ledger. Do not trigger for ordinary prose polishing, independent theorem proving, or comparing two already completed artifacts. For consequential intermediate-to-final projections, preserve claim-bearing context across each inspected transformation and distinguish local fidelity from source-to-final fidelity.'
---

# Semantic Transformation Integrity - v1.3 (projection-chain candidate)

## Owned outcome

Produce or audit **one source-to-target transformation** with an inspectable mapping of meaning-bearing anchors. Keep the domain authoring tool responsible for creating the artifact; this Skill owns the transformation's semantic correspondence, not output rendering, application correctness, or regulatory certification.

## Inputs and limits

Identify the exact accessible original, target representation and version, intended transformation, allowed simplification/approximation, and owner-protected facts. If the source or target was not actually inspected, label it `NOT_INSPECTED`, not equivalent. Preserve original terms alongside normalized interpretations. Never import assumptions from another account or decide project authority from a filename.

## Procedure

1. **Define admissible changes.** Distinguish translation, format conversion, normalization, abstraction, compression, semantic redesign and intentional specification change. A new claim requires explicit authorization; do not smuggle redesign into translation.
2. **Extract critical anchors.** Identify referents/IDs, definitions, scope and population, negation/modality, logical quantifiers and conditions, numeric values, dimensions/units/rounding, temporal order, causal direction, obligations, uncertainty and citations. Select anchors relevant to the actual artifact rather than exhaustively enumerating trivia.
3. **Map original to target.** For every consequential anchor record exact source and target locators, allowed transformation rule and status: `PRESERVED`, `INTENDED_DELTA`, `LOSSY_WITH_DISCLOSURE`, `MISMATCH`, or `UNINSPECTED`. An omitted anchor is not automatically harmless.
4. **Challenge a consequential mismatch.** Check one example or counterexample that distinguishes changed semantics when needed (e.g., strict versus inclusive threshold; null versus zero; assumption versus result; inclusion versus exclusion of a population). Consult the mathematical, software or data specialist only if a distinct formal verification is required.
5. **Repair within scope or escalate.** Correct a demonstrable mapping mistake if authorized, then reinspect the changed target. When source meaning is ambiguous, preserve both readings and request a domain-owner decision rather than silently deciding.
6. **Report precise integrity scope.** Return the mapping table, material deltas, uninspected sections, and next repair or hold. A static anchor comparison is not a universal mathematical equivalence proof.

Read [anchor examples](references/anchor-map.md) when mapping a mixed technical representation, distinguishing source ambiguity from completion or repair, or checking control-dependent behavior; use [routing contrasts](references/routing-cases.md) if ownership is uncertain.

## Output contract

Return `source_and_version`, `target_and_version`, `allowed_change`, `anchor`, `source_locator`, `target_locator`, `mapping_rule`, `status`, `consequence`, `next_action`; end with `SEMANTICS_PRESERVED_IN_INSPECTED_SCOPE`, `MATERIAL_DELTA`, or `UNRESOLVED` and the qualification. Do not issue compliance, readiness or scientific-validity certification.

## Routing boundary

- Ordinary prose rewrite/translation style -> `human-writing-craft`; mathematical proof validity -> scientific proof owner.
- Two or more already completed related deliverables -> `cross-artifact-consistency-auditor`.
- File/link existence and integrity -> `artifact-delivery-integrity`.
- Dataset schema or code implementation -> use its domain authoring Skill for actual changes.

**Characteristic failure:** A report-to-table conversion drops an inclusion condition while retaining the same column titles. A successful parser or matching row count does not show semantic preservation. Retain the condition or disclose a scope-changing delta.

## Optional finite regulatory and temporal transformation extension (v1.2 candidate)

When a legal or regulatory source becomes an executable rule representation, bind the actual authoritative text/version and source locators; distinguish jurisdiction, rule applicability/effective clock, availability/knowledge clock, interpretation, technical requirement and advice. Preserve role/recipient, obligation, prohibition, explicit permission, exemption, substitute duties, silence, conflicts and exception-to-exception priority. Do not turn unknown into false, adjudicate open legal predicates through arbitrary thresholds, or assume the latest published rule governs older events. Preserve alternative readings until the relevant authority resolves them. Compare the complete joint effect vector on the same admissible world, including partial facts, instead of unpaired sets of outcomes. Test boundary dates, interacting exceptions and scope; a syntactic change alone is not necessarily a behavioral mismatch.

For an explicitly bounded finite model, use [finite regulatory transformation](references/finite-regulatory-transform.md) and optionally `python -B scripts/rule_semantics.py audit examples/gdpr_scoped_lossy.json`. The helper also projects compatible outcomes for incomplete facts and finds a minimum sufficient field set or collision; it returns minimal fact certificates for a mismatch in the declared model. Read [helper contract](references/rule-helper-contract.md) before using. It checks a hand-authored source interpretation against a modeled target; it is not a legal authority, full defeasible logic, compliance checker, or proof of actual implementation. Unknown source, unresolved interpretation, unavailable applicable rules or incomplete domain require a scoped hold or qualified result. No automatic compliance, legal validity or permission to execute. Use direct anchor mapping when sufficient.

## Preserve meaning through intermediate projections (v1.3)

When one source becomes an intermediate table/model/translation and then a document, slide, visual, or caption, test each consequential edge AND the end-to-end source meaning. Bind a stable source anchor to the visible target assertion, not just a copied value. Track required co-context (denominator, scope, uncertainty, evidence type or exception) and any deliberately lossy projection. A qualification can be necessary even when the numerical value survives unchanged. Distinguish absent, contradicted, deliberately omitted without changed implication, and uninspected. A valid intermediate-to-target transformation cannot recover a qualification that was already lost upstream. Do not turn an audience-specific omission into a universal negative assertion.

Read [projection-chain integrity](references/projection-chain.md). Use Multi-Format Deliverable Production for constructing several coordinated outputs and change dependencies; Cross-Artifact Consistency Auditor for comparing completed related outputs. Do not introduce a production schema when a direct source-to-target mapping suffices.
