---
name: cross-artifact-consistency-auditor
description: 'Plain language: check whether my documents, spreadsheets, figures, and release notes agree with each other on names, numbers, units, dates, and claims. Audit semantic consistency among two or more related documents, spreadsheets, figures, release notes, source specifications, evidence records, or versioned deliverables that describe the same system, study, decision, or result. Compare names, definitions, units, dates, provenance, assumptions, status and claims in a source-linked anchor matrix, distinguish intended variations from contradictions, and identify scoped repairs. Do not use for a single-file visual check, checking ZIP/file existence, general source discovery, or verifying one contested scientific claim in isolation.'
---

# Cross-Artifact Consistency Auditor

## Owned outcome

Determine whether a **declared set of related artifacts agrees on the facts and semantics that must remain common**. Produce an inspectable cross-artifact anchor matrix and discrepancy disposition. Do not confuse physical deliverability with semantic agreement or conflate deliberately different scenarios, release versions, units or observation times.

## Input contract

Require the target artifact set, their roles and versions, the common topic/system, the intended comparison or invariants, and any authoritative definitions or explicit owner decisions. State which original bytes/pages/cells/lines were actually opened and which are absent, redacted or only summarized. If the intended invariant is unknown, identify a minimal candidate set of consequential anchors and label it provisional. Never infer current project authority from an older filename or public-facing summary.

## Workflow

1. **Fix the comparison boundary.** Identify what the artifacts jointly describe, what is expected to remain invariant, and which differences are intentional (scenario, audience, data vintage, release, simulation, translation, or reporting cutoff). Compare like-for-like; keep incompatible scopes separate.
2. **Extract source-linked anchors.** Focus on consequential entity names, variable definitions and units, measurement or population boundaries, source IDs/revisions, dates and time zones, numbers and formula semantics, constraints, methods, assumptions, project or release status, and acceptance or public claims. Use exact pointers to the inspected artifact; never invent a cell, page, hash or line.
3. **Normalize safely.** Convert equivalent formats only with a stated rule (e.g., unit conversion and rounding tolerance, time-zone reference, dataset version). Preserve original text beside normalized interpretation. Do not silently rewrite a term of art, transform a research index into GDP, or reinterpret a protected status.
4. **Classify each anchor comparison.** Use `MATCH`, `INTENDED_DIFFERENCE`, `CONFLICT`, `UNRESOLVED`, or `NOT_INSPECTED`. An omitted anchor can be `UNRESOLVED`, not automatically a contradiction. For conflicting sources, record the project's designated owner or `AUTHORITY_UNVERIFIED`; do not elect the newest file or the majority vote as ground truth.
5. **Localize consequences and repairs.** For a `CONFLICT`, name each artifact/locator, the exact semantic difference, its impact on a claim or decision, the accountable owner, and the smallest proposed correction or question. Separate source corrections from downstream report edits; never edit records without task permission.
6. **Bound the conclusion.** Report the audited anchors and files, excluded/unopened surfaces, unresolved comparisons and whether the inspected subset agrees in scope. Recheck affected anchors if an authorized change is actually made; do not pronounce the overall project validated.

Read [anchor schema and worked examples](references/anchor-matrix.md) if the comparison involves mixed versions, units, or status language. Read [routing contrasts](references/routing-cases.md) only if this operation might be owned by another Skill.

## Conditional authority-chain consistency

When related artifacts make a shared readiness, release, certification, approval or operational claim, semantic agreement alone is insufficient. Discover the applicable current authority rule from the project, bind the claim to its exact subject/version/environment and classify artifacts as designated decision records, eligible evidence, derived summaries, non-authoritative copies, historical records, simulations or unresolved. A record may be authoritative for one claim but not another. Trace each material dashboard/scorecard field and outward packet claim to the designated evidence and decision record, including dependency revisions and qualifications; a green value copied from an ineligible source is not supported even if all copies agree. Identify stale dependencies, circular support, split authority and verified refresh versus manual or unexplained edits. Preserve the difference between evidence, authorized human decision and actual deployment/use. Use the [authority-chain examples](references/anchor-matrix.md#authority-chain-consistency) when these distinctions can alter the verdict. If no governing authority rule is accessible, report unresolved authority rather than creating one or certifying readiness. Use acceptance evidence trace for the distinct question of whether requirements were met.

## Output contract

Return an anchor table with `anchor_id`, `expected_relation`, `artifact_and_locator`, `observed_value_or_claim`, `normalized_value_and_rule`, `version_or_time_scope`, `source_role_or_authority`, `classification`, `decision_impact`, and `repair_owner_or_missing_source`. Conclude with a discrepancy list ordered by consequence, an explicit covered/uncovered scope, and one smallest actionable next step.

## Direct nontrigger

For a single DOCX layout review, rely on document visual QA. For a missing ZIP/download link, use `artifact-delivery-integrity`. A disagreement about whether one scientific proposition follows from two sources belongs to `evidence-claim-lineage` or the domain reviewer. This Skill is for **cross-artifact invariants and compatibility**, not every document request.

## Characteristic failure

One dataset documentation file describes an *illustrative activity index*, but a dashboard labels it GDP. Passing file integrity checks cannot make the labels equivalent. Flag a `CONFLICT` with both locators, its affected chart/claim, and the responsible project owner. Do not automatically relabel the source or announce the dashboard's GDP claim as true.

## Authority and composition

`artifact-delivery-integrity` verifies files, ZIP members and links; this Skill checks shared meaning **across** related artifacts. `semantic-transformation-integrity` (if available) checks fidelity of one source-to-output transformation; `evidence-claim-lineage` traces support for specific propositions; `acceptance-evidence-trace` (candidate) checks whether acceptance criteria were met. Domain owners retain science, finance, release, security, and project truth. Use a secondary Skill only for an actually distinct unresolved dependency. No protected material access, repository modification, external posting or approval flows are granted here.

## Evolution rule

On a new authoritative definition, version, measurement, owner decision, or actual correction, re-examine **only impacted anchors and dependent outputs**; preserve the former comparison and any deliberate difference. Do not add this to every ordinary artifact workflow or claim improved accuracy without observing outcomes.
