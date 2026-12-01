---
name: scientific-reference-guard
description: Experimental opt-in tool for verifying whether a candidate cited work is linked to the raw bibliography of a specific historical manuscript version. Use for citation identity, OpenReview/arXiv revision provenance, PDF hashing, chronology, and conservative prior-art evidence. Never judge scientific novelty or priority automatically.
---

# Scientific Reference Guard — v1.1 local reconciliation candidate

## Mission
Preserve manuscript version and cited-work identity across original bibliographies. This skill is **not** a scientific novelty evaluator or a judge of equivalent mechanisms. Tests show synthetic fail-closed behavior, not historical accuracy, model creativity, or certified priority.

## Workflow
1. Pin the declared manuscript and candidate identities, exact target version and authorized source locator. For an explicitly authorized benchmark, also pin its ZIP/member SHA256 and immutable target/candidate indices; do not reopen frozen or protected cases. No historical benchmark is required for ordinary opt-in source checking.
2. Retrieve the actual *earliest submitted* target version and each relevant later version. Record primary official version metadata and the complete PDF bytes. If retrieval or version history is missing, stop with `UNRETRIEVABLE_OR_UNVERIFIED`.
3. Compute SHA256 from downloaded PDF bytes; compare to saved expected hash. Locate raw original reference text and page in that same PDF. Prefer the full bibliography section and preserve its page context; a title search alone does not prove absence.
4. Reconcile exact title, full author names, year, and an actual shared DOI/arXiv identifier within one reviewed bibliography entry. Do not remove meaningful identifier punctuation, accept identifier prefixes, expand initials by guessing, or join adjacent entries. Title-only, similarity-only, and index-first matches are **insufficient**. Preserve conflicts without hiding them. Ambiguous punctuation, author variants, joined spans or conflicting visible identifiers require source review.
5. Apply as-of publication/first-claim chronology only *after* identity. Channel-specific first-post timestamps do not establish absence elsewhere.
6. Execute `scripts/linkage_guard.py` only with locally accessible, byte-hashed documents. Supply `expected_target_id` and the same declared `target_id` in each version record for explicit target binding. The checker refuses malformed records, mismatched target IDs, duplicate labels, skipped numbered revisions, wrong page spans and identifier conflicts. It checks declared metadata and exact bytes, **not authenticity of official history, source identity, or the caller-supplied single-entry boundary**. Legacy calls without target pins remain conditional. Treat the legacy `NOT_FOUND_AFTER_EXHAUSTIVE_VERSION_CHECK` and `LATER_REVISION_ONLY` outputs as exact-title/identifier search over supplied checked PDFs only; an alternate title with a possible identifier match requires abstention. Neither status proves global absence of a work or its mechanism.
7. Preserve explicit abstentions. Never `AUTO_REJECT_NOVELTY`, certify originality, or infer mechanism equivalence. The raw text link to a citation is separate from overlap of methods.
8. Before scaling, use fresh public or synthetic adversarial cases: same title/wrong identity, identifier prefixes and punctuation, cross-entry spans, later-only citations, missing SHA/version, reversed or incomplete version order, cross-manuscript mix, and an older positive control. Expand a historical cohort only under its current authorization and actual source coverage, never on synthetic test passes alone.

## Local tests and provenance
`PYTHONPATH=scripts python -m unittest discover -s tests -q` (requires PyMuPDF). The included unit fixtures are synthetic generated PDFs and have **not** been evaluated against dated manuscript snapshots.

Candidate state 2026-10-29: 11/11 synthetic checks passed, 0 verified first-case historical version PDFs, 0 human mechanism labels, 0 matched-budget creative model comparisons. No installed skill was modified. For real use, retain a separate evidence ledger with source URL, HTTP retrieval status, access date, SHA256, version date metadata, reference page, and failure codes. Make no priority claim on the basis of this script alone.

Local v1.1 development scope: preserve the original 11 synthetic tests; add `tests/test_revision_binding.py` for the stricter identity and revision contract. These are local software checks only, not a historical cohort, source retrieval, mechanism judgment, or observed model trial.
