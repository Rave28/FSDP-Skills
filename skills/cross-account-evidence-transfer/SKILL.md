---
name: cross-account-evidence-transfer
description: Prepare, receive, or reconcile a source-grounded Portable Knowledge Handoff (PKH) within a ChatGPT account or across accounts, chats, disconnected projects, or environments. Use for explicit handoffs for continuation, verification, independent evaluation, advice, knowledge transfer, reproduction, or returning findings from a branch. Select purpose-specific context, preserve lineage and evidence, verify packet bytes and dependencies, separate protected evaluation material, and review return deltas without overwriting authority. Supports multilingual transfer requests. Skip routine summaries, simple same-project resumes/checkpoints without a transfer need, ordinary retrieval, generic file backup, automatic account synchronization, or Skill installation.
---

# Cross-Account Evidence Transfer — PKH/1 candidate

## Distinct outcome

Transfer **attributable knowledge**, not account authority. Produce a portable handoff that a receiving account can inspect and selectively use without assuming access to source files, installed Skills, account memories, connected apps, approvals, credentials or protected research. The handoff is a **derived evidence package**, not a live link or independent replication.

## Scope and input contract

Establish the source and intended destination, the particular work to continue, the user's explicit transfer scope, accessible original files and connectors, any version cutoff, protected/non-shareable classes, and desired package format. If only partial data are accessible, proceed within that scope, label it partial and preserve exact missing-source locators. Do **not** search unrelated projects/accounts or access external records without the corresponding permission.

When the request is merely to summarize, retrieve, continue or audit material in the **same** active context without a portable handoff need, use the existing retrieval, continuity, claim-lineage, or domain owner instead. A project-specific authority policy always remains with that project's responsible Skill and primary sources.

## Purpose-aware portable handoff (PKH/1)

Start from the receiving task rather than the sender's full history. For a routine same-project continuation with sufficient accessible context, reuse native Project sources or a small state note; do not force a ZIP. For a consequential explicit transfer, select one primary purpose (continuation, verification, independent evaluation/solve or judge, advisory, knowledge transfer, reproduction), recipient scope and branch. Split incompatible purposes into separately reviewed packets. Preserve the archive at the source; keep a short `START_HERE.md` and `RECEIVER_TASK.md` first, selectively load the state, evidence and originals. Record gaps even if the recipient can do independent work. See [PKH profiles and protocol](references/pkh-protocol.md).

For blind evaluation, construct the input from a positive allowlist before the receiver sees any archive, earlier answer, scoring or evaluator-only material. Review filenames, manifest, citations, prompts, summaries, code, examples, metadata, and combinations of files for direct and indirect disclosure. Keep protected/unknown items, private review records and answer keys physically out of the receiver packet, not merely in a folder the receiver is asked to ignore. Distinguish an independent attempt from judging a supplied candidate; preserve output before any later reveal; do not claim isolation or causal uplift from another chat/account alone. For authorized independent advice, control exposure similarly. See [receiving and returning work](references/pkh-receive-return.md).

For an explicit material ZIP, optionally use the local [PKH helper](references/pkh-local-tools.md) and `scripts/pkh.py`. Stage only reviewed payloads in a separate directory; bind exact file and whole-packet review to scope, purpose, selected records and bytes; generate a byte-verified manifest. Preserve missing routes without deleting valid alternatives. Never create review receipts automatically just because a hash matches. Use the older receiver-bound projection below for its distinct destination admission semantics, not as a substitute for original inspection. A new packet with matching checksums is still only a local deliverable until received and re-admitted. For a return packet, bind to the exact base packet and branch, carry new results and explicit changes, and reconcile against current state rather than replaying or replacing the base. The helper is advisory and never applies changes. For actual reproduction, use Reproducibility Capsule Builder for recipe, environment, inputs, expected checks and observed reruns.

Use [platform/source notes](references/pkh-platform-and-sources.md) for route selection and source limits; verify live capabilities if they matter. Use [validation and preservation](references/pkh-validation.md) for local evidence, not as a mandatory workflow or proof of real transfer success. Localize output, prompts and action labels to the receiving task; preserve stable IDs and technical syntax. If a meaningful interactive handoff choice or resume boundary exists, use Adaptive Interaction Design's native controls when supported; provide an equivalent text instruction. Do not force an approval prompt for authorized work or create a false background wait.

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
