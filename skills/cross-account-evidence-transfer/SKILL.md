---
name: cross-account-evidence-transfer
description: Prepare or reconcile a portable, source-grounded handoff of research findings, work decisions, reusable methods, and selected artifacts between separate ChatGPT accounts or disconnected projects when the user explicitly requests such a transfer. Produce a sanitized export with an evidence/source manifest, access limits, conflict records, and receiving-side re-admission steps. Do not trigger for an ordinary summary, a single-project checkpoint, source retrieval alone, Skill installation, automatic account synchronization, or a generic file backup.
---

# Cross-Account Evidence Transfer

## Distinct outcome

Transfer **attributable knowledge**, not account authority. Produce a portable handoff that a receiving account can inspect and selectively use without assuming access to source files, installed Skills, account memories, connected apps, approvals, credentials or protected research. The handoff is a **derived evidence package**, not a live link or independent replication.

## Scope and input contract

Establish the source and intended destination, the particular work to continue, the user's explicit transfer scope, accessible original files and connectors, any version cutoff, protected/non-shareable classes, and desired package format. If only partial data are accessible, proceed within that scope, label it partial and preserve exact missing-source locators. Do **not** search unrelated projects/accounts or access external records without the corresponding permission.

When the request is merely to summarize, retrieve, continue or audit material in the **same** active context, use the existing retrieval, continuity, claim-lineage, or domain owner instead. A project-specific authority policy always remains with that project's responsible Skill and primary sources.

## Build the handoff

1. **Bound what was inspected.** Name each surface actually searched and each original opened. Separate `OPENED_ORIGINAL_BYTES`, `OPENED_TEXT`, `METADATA_OR_SEARCH_HIT`, `SOURCE_REPORTED`, `UNAVAILABLE` and `EXCLUDED`. A remembered title is not a verified original; duplicates are not independent findings. Use a broad coverage auditor only if the user asked for exhaustive discovery.
2. **Select what may be carried.** Include only the evidence, decisions, methods and optional selected files needed for the receiving purpose. Default to **minimum necessary sanitized derivatives and source pointers**. Exclude secrets, protected answers, private holdouts, sensitive personal/third-party content, restricted code, licensed full texts and irrelevant account history unless a separate explicit, lawful transfer scope supports them. Redaction is a best-effort content review, not a confidentiality certification. If uncertain, omit raw content and record a pointer/missing dependency.
3. **Preserve source-to-claim lineage.** For every consequential claim or finding record source locator, original identity/version/date, exact scope/units/assumptions, evidence class and whether its original was inspected. Keep positive results, failed branches, counterexamples, alternatives and superseding decisions. Distinguish observed behavior from proposed changes, local checks from external runs, and scientific validity from method advantage. See [transfer contract](references/transfer-contract.md) when constructing an actual packet.
4. **Separate state from authority.** Record latest supported task status and the event it reflects. The originating account's permissions, owner grants, repo or release status, native Project instructions, Skills, connected apps and memories do **not** transfer with a file. Label each such item `RECHECK_AT_DESTINATION`; never mark it already adopted. If source records disagree, preserve the conflict and pass it to `operational-state-reconciler` only when an actual status dispute matters.
5. **Construct a scoped handoff.** Normally deliver `START_HERE.md`, `SOURCE_MANIFEST`, `CLAIM_DECISION_REGISTER`, `GAPS_AND_EXCLUSIONS`, `RECEIVER_ADMISSION`, and `NEXT_EXACT_STEP`; include original files only where explicitly in scope, accessible and permitted. A small text-only package is acceptable when a ZIP adds no value. Give the receiving party a prioritized reading order, not an unconditional bulk prompt.
6. **Verify only what is verifiable.** Check exact created file paths, archive member readability, safe relative ZIP paths, and source hashes only for bytes actually accessed. Make manifest references resolve where embedded; label external refs as external. Inspect the final packet for inadvertently copied sensitive items. If a package or receiver cannot be accessed, report the gap instead of manufacturing a successful transfer. Format-specific artifact verification stays with the relevant file/`artifact-delivery-integrity` owner.
7. **Prepare destination re-admission.** Instruct the recipient to compare destination original sources, Skill versions, project governance and host access before relying on imported claims or installing candidate Skills. Record `ACCEPT_AS_REFERENCE`, `VERIFY_SOURCE`, `HOLD_CONFLICT`, `EXCLUDE`, or `REQUEST_SCOPE` per important item. Require native permission/consent checks for actual destination actions. Read [receiver admission](references/receiver-admission.md) when the user plans a live receiving-side continuation.

## Optional receiver-bound dependency check

For a material packet with alternative support paths, inaccessible originals, changed revisions or destination-specific reviews, use [receiver-bound dependency closure](references/receiver-bound-closure.md). Bind the reviewed payload and exact dependency records to the packet, origin, recipient and purpose. Separate packet presence from original inspection and reference availability from validity. Run the optional local `scripts/transfer_projection.py` on declared metadata when the distinction changes the next action. Preserve independent viable routes when another is blocked; hold unsupported, stale or circular routes. Do not infer authority or a higher evidence class from a successful projection. Never treat this local audit output as an automatically shareable packet.

Use the requested handoff language. Do not infer permission to enable schedules or make paid calls from export permission.

## Output and completion boundary

Report `scope`, `source_coverage`, `included_and_excluded`, `evidence_grades`, `conflicts`, `handoff_files_verified`, `receiving_account_actions_unperformed`, and **one** `next_exact_step`. Use `PACKET_CREATED_LOCAL`, `RECEIVER_REVIEW_PENDING`, `SOURCE_INCOMPLETE`, or `NOT_CREATED` as appropriate. No action in this Skill by itself installs, shares, synchronizes, imports, modifies, authenticates or publishes anything in another account.

## Routing, negative transfer and nontriggers

- `context-continuity` retrieves user-approved saved context; it does not automatically authorize a cross-account export.
- `source-coverage-cartographer` inventories an exhaustive source universe; this Skill uses its results only when relevant.
- `evidence-claim-lineage` resolves disputed scientific/source claims; this Skill preserves their evidence class rather than revalidating them.
- `operational-state-reconciler` resolves conflicting task status; `long-horizon-executor` performs authorized work after transfer.
- `authorization-scope-ledger` may help with *multiple disputed human approvals*; the receiver's native permissions still govern.
- `skill-library-governor` decides whether an imported Skill is compatible; `skill-supply-chain-intake` reviews third-party Skill packages before adoption.
- RaSeen, REFLEX, FSDP and other specialist projects retain their own frozen studies, evidence and authority boundaries. Never export private kernel details, protected tests or sealed sources merely to make a handoff feel complete.

**Failure examples:** A source account exports a Skill ZIP; the receiver assumes it is installed. A private Drive URL is copied; the receiver assumes it can open it. Three archived copies of one result are called three independent confirmations. In all cases correct the destination status without erasing the useful provenance.

For trigger contrasts and unsuitable uses, read [routing examples](references/routing-cases.md) only when needed.
