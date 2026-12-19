---
name: as-of-evidence-eligibility
description: 'Plain language: check whether a source, dataset or document version was actually available and usable at a past decision date, without leakage. Assess whether a particular source claim, dataset value, document revision or observed fact was actually available and semantically usable at a specified historical decision time, outside any one domain''s proprietary vintage rules. Track event time, first publication, source version, retrieval or report time, revisions, definitions, units and source identity; return a scoped eligible/hold/late verdict with missing provenance. Use for historical forecasting, backtests, retrospective decisions and leakage-sensitive evidence reuse. Do not use for ordinary date lookup, causal-effect attribution alone, or to override REFLEX''s domain-specific vintage admission.'
---

# As-Of Evidence Eligibility

## Owned question

Answer **could this exact version and definition of a fact have been known at decision time `t`?** Observation date, release date, retrieval date and later revision are different. This Skill supplies a cross-domain evidence-availability record; it does not certify a domain-specific source or causal forecast performance.

## Input

Take the decision/action timestamp with timezone and information policy, the exact source/value/claim used, its original locator and identity, observation or reference period, first accessible publication (or availability interval), revision history, definition and unit at that vintage, source capture evidence and intended use. Treat undated secondary tables as `SOURCE_REPORTED` until a historical version is inspected. Unknown time zones/precision must remain unknown.

## Procedure

1. **Freeze the target.** Specify the exact claim/value, units, population/location, definition, and information cutoff. Do not silently replace a first-issued figure with today's revised figure under the same series identifier.
2. **Build a typed chronology.** Record measurement/reference period, publication or release time, first demonstrated availability, effective date, retrieval, revision, decision, and later retrospective reporting. Preserve time intervals where only date-level evidence exists.
3. **Bind content to the historical source.** Note actual original text/row/table/snapshot and version; validate extraction identity conceptually, including unit/definition changes and transformations. A checksum of the wrong file proves nothing about a value. If content binding is not inspected, do not issue a strong availability verdict.
4. **Assess as-of eligibility.** An exact version shown to be available no later than the cutoff and matching the requested definition can be `ELIGIBLE_WITH_SOURCE`. Known future release is `INELIGIBLE_LATE`. Missing primary release/capture is `HOLD_PUBLICATION_EVIDENCE`; incompatible definition/unit is `HOLD_SEMANTIC_MISMATCH`; conflicting records yield `UNRESOLVED`.
5. **Prevent hindsight leakage.** A later backfill may share an old reference period without being information then available. Keep first vintage, revisions and corrected truth separate; specify the applicable historical use policy instead of rewriting it.
6. **Route domain authority.** REFLEX real-data and frozen benchmark admission belongs to `reflex-vintage-provenance-guard`; experimental causal attribution belongs to `temporal-attribution-auditor` or the experiment owner. This Skill's general timeline cannot overrule their results. No mutation, forecasting run or policy activation follows from an eligibility card.

## Deliverable

Provide `decision_clock`, `claim_value_and_definition`, `original_source_locator`, `observation_period`, `release_and_first_availability`, `revision_used`, `units_or_population`, `content_binding_status`, `eligibility_verdict`, `leakage_risk`, `missing_evidence`, and one exact source-recovery or decision step. Read [historical information card](references/historical-information-card.md) when more than one vintage or source family is at issue.

## Negative triggers

A source is simply recent, or the user requests a normal chronology: answer directly. A later scientific result is wrongly attributed to an earlier intervention: use temporal attribution. Do not force every dataset into this audit or claim that a timestamp alone verifies content authenticity.

## Optional shared-clock and actionability check (RM1 W06J2)

Restore the historical [clock uncertainty and actionability](references/clock-actionability-w4h.md) operation: distinguish jointly admissible clocks from independent interval estimates, public release from actual receipt, and receipt from actionable processing-ready time. For a justified affine box with common error primitives, use [exact shared-clock bounds](references/shared-clock-box.md) and `python -B scripts/clock_bounds.py examples/shared-clock.json`. Require nonempty admitted joint timing support and exact content/semantic/policy evidence; hold mixed or inconsistent timing and missing required stage. Report attaining endpoints and separate stage verdicts. Do not use the helper for unmodeled chronology constraints or override domain admission.
