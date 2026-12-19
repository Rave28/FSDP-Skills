---
name: source-coverage-cartographer
description: 'Plain language: search exhaustively across my files, repositories, or literature and report exactly what was covered, missed, or inaccessible. Audit coverage of a declared project, account, repository, literature set, Library collection or multi-archive history when the user explicitly requests broad or exhaustive discovery. Map accessible surfaces, discovered hits, actually opened originals, duplicate evidence and unexamined or inaccessible material; state a bounded denominator. Do not trigger for one known file, routine context retrieval, or proving a particular scientific claim.'
---

# Source Coverage Cartographer v1.1

## Scope gate

Choose an enumerable corpus or explicitly mark the corpus denominator unknown. Follow pagination within the user's authorized surface, but never infer access to all chats, all connected apps, or private evaluation data from a search result. `SEARCH_HIT` does not imply `ORIGINAL_OPENED`; a byte-identical archive copy is not another experiment. Record whether the scan ended due to paging, cap, missing connection, time boundary or actual universe exhaustion.

Read [routing cases](references/trigger-cases.md) only to check activation ambiguity. Move claim assessment to `evidence-claim-lineage` or the domain owner only if a specific contested proposition needs it.

## Input contract

Accept the scope the user actually authorized, relevant date windows and source types, access tools currently available, and any provided manifests or archive roots. A requested “all files” search does not imply access to every project, conversation, connected account, or private evaluator.

## Operation

1. Define the **claimed source universe** in terms that can be tested: surfaces, folders, accounts if expressly permitted, archive versions, dates and query coverage. Record exclusions before claiming completeness.
2. Inventory each accessible retrieval surface using its genuine tool/query and follow available pagination where in scope. Distinguish `INDEXED`, `SEARCH_HIT`, `OPENED_TEXT`, `OPENED_ORIGINAL_BYTES`, and `CHECKED_CONTENT`; do not count a snippet as full review.
3. Track discovery counts with denominators and tool/page limits. Use exact hashes to group byte-identical copies when available; where no raw bytes exist, label similarity as possible duplication, not exact identity.
4. List unsampled items and unavailable zones separately (private conversations, unconnected apps, inaccessible Library paths, archived originals, sealed evaluation). Preserve source IDs/locators that would make an audit repeatable.
5. State a *bounded* coverage conclusion: “complete for these inspected ZIP members” or “partial for available Project index,” never “all account history verified” without a complete enumerable corpus and genuine access.

## Output contract

Return a coverage map: `surface_and_scope`, `retrieval_method`, `items_indexed_or_discovered`, `items_opened`, `original_bytes_checked`, `duplicates`, `pagination_or_filter_limits`, `unavailable_or_unsampled`, `coverage_verdict`. Provide a concise source register; hand off actual claim verification to its owner.

## Direct-answer nontrigger

For “Summarize the attached CURRENT_STATE.md,” open and summarize that file directly. No universe map is needed.

## Failure case

A thousand Library metadata hits are reported as a thousand original reviewed studies, while no complete native chat export was available. Correct the count and distinguish metadata coverage, inspected documents and independent experiments.

## Authority and composition boundary

Coverage does not prove claims, disclose inaccessible data, authorize a broader cross-project search, or operate a remote account. `context-continuity` retrieves explicitly indexed approved context; `context-engineering` chooses context to load; `evidence-claim-lineage` checks substantive assertions; `cross-account-evidence-transfer` transports approved evidence. Use the relevant retrieval connector under its own permissions and identify access limits.

## Optional revision-bound coverage projection (v1.1)

For a consequential broad scan with repeated locators, overlapping pages, changed revisions or a known source manifest, preserve the denominator and evidence separately. Identify each target by a source identity qualified to its namespace and exact revision; reconcile aliases only with independent identity evidence. Do not substitute a repeated search hit or a byte-identical different source for an unopened target. Distinguish logical revision count, physical read observations, distinct observed digests and independent research evidence. Exhausting a query does not enumerate the entire corpus.

Use [revision-bound coverage and exact gap recovery](references/revision-bound-coverage.md) for the finite record contract and optional helper. `python -B scripts/coverage_projection.py examples/coverage-snapshot.json` checks a supplied synthetic record. For a known text extent, union only inspected ranges from the same source, revision, and identified text representation; return the missing half-open intervals. Treat a new extraction/parser version as a new representation, not an interchangeable coordinate frame. Keep raw-byte and checked-content requirements separate even after every text interval has been opened. Reconcile conflicting digest observations rather than silently selecting the matching one. Reuse valid earlier reads only at the exact matching target revision, and bind downstream coverage claims to both the universe and the observation-set digests.

The helper is advisory record arithmetic, not a crawler, authentication mechanism, actual source access grant, claim reviewer, security proof or estimate of account-wide coverage. Its completion verdict means only that supplied observations meet the specified finite requirements. If the corpus is unknown, report the admitted candidate count without a coverage fraction. For a simple source lookup, skip this procedure and use the direct retrieval tool.
