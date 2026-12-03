# PKH/1: purpose-aware portable handoff

## Choose the lightest adequate route

Use the same-account native project context for an ordinary continuation if the relevant originals and current state are accessible. A branch is inherited context, not an independent evaluation. Save a concise current-state response as a project source when authorized or instruct the user to do it; do not claim a save without observed action. For a cross-project or cross-account handoff, a missing original, bounded revision, independent review, or exact rerun, use a purpose-specific portable packet. The source's archive remains private unless sharing is explicitly in scope. Shared links and spaces are conveniences, not immutable snapshots or authorization to disclose everything. Do not turn every simple handoff into a ZIP.

## Six profiles, with different information contracts

| Purpose | Include when material | Keep out or separate | Receiving deliverable |
|---|---|---|---|
| CONTINUATION | current goal, state, constraints, lineage/cutoff, accepted and rejected results, frontier/dependencies, exact next action, original files needed now | unrelated history, protected material, historical approvals as live grants | reconstructed state, re-admitted next action, actual work |
| VERIFICATION | exact claim, assumptions, units, source versions, evidence, input, checks and observed outputs | unsupported claims treated as verified, protected evaluator data | per-claim accepted / disproved / insufficient, with evidence |
| INDEPENDENT_EVALUATION | SOLVE: task, permitted input/tools, nonrevealing criteria; JUDGE: also the assigned anonymized candidate output | reference answers, prior scores, solver histories, identity/style clues if blind, private holdouts, unrestricted source pointers; review all indirect clues | frozen first output, exposure record, evaluation only after applicable evidence is allowed |
| ADVISORY | problem, objectives, constraints, relevant facts, decision question, alternatives if needed | recommendation or framing that would anchor an intended independent first opinion | scoped advice with rationale, alternatives and unresolved questions; no execution authority |
| KNOWLEDGE_TRANSFER | reusable claims, methods, negative results, source lineage, applicability and transfer conditions | source project objectives, roadmap/authority not required by the consumer | reference knowledge and proposed adaptation, not source-project continuation |
| REPRODUCTION | result target, exact input/code/versions, commands, seed/environment, expected outputs and tolerances | unrelated archives, credentials, protected inputs not approved for transfer | observed rerun with comparison, partial recipe if dependencies absent |

Choose SOLVE or JUDGE before any evidence exposure. A reproduction packet usually includes expected outputs; it is not a blind evaluation packet. For independent advice choose an explicit exposure contract or use SOLVE if appropriate. Do not use retrospective suppression to claim a receiver has never seen an answer. Separate incompatible profiles into distinct packages with new identifiers.

## Two archives, three reading layers

The sender-private record contains raw history, excluded material, scope decisions, private transfer review receipts and pointers to restricted sources. It is NOT part of the destination packet. Never rely on a folder label such as DO_NOT_READ to protect information inside a recipient-visible ZIP. The receiver packet contains only reviewed bytes and metadata for the intended purpose.

- L0: START_HERE.md, RECEIVER_TASK.md, GAPS_AND_EXCLUSIONS.md (safe descriptions only); current state and exact next action when continuing. Keep the initial read short and immediately useful.
- L1: reviewed source/evidence/decision register, definitions, dependency graph, relevant artifact references and, when appropriate, execution recipe. A manifest is not a replacement for a meaningful source locator. Preserve branch, cutoff, original event/observation time, report time and current applicability separately.
- L2: exact permitted originals and relevant archive segments. Read selectively. Large originals can be separate, independently pinned shards or authorized pointers; do not split a dependency silently. A pointer does not give receiver access to its target. Do not assume ZIP support; give a small standalone Markdown start prompt and exact attachments when needed.

For simple transfers the three layers can be sections of one text document. For material ZIPs use stable opaque identifiers, selected relative paths and exact digests. A private review binds the selected item, purpose, recipient and exact bytes; a second whole-packet review binds the *combination* including metadata and context. A safe item can disclose a protected answer in combination with other items. Human/agent semantic review is required; no hash or label classifier supplies it automatically.

## Lifecycle and handoff

1. Bind origin, intended receiving task, destination, project/branch, source cutoff and current authorized disclosure. A native conversation ID is known only if actually recovered; otherwise use an explicitly portable alias.
2. Inspect sources proportionately. Record original bytes/text/report/search-hit status. Select minimal context sufficient to accomplish the receiving job, plus all material dependencies or explicit gaps. Avoid hiding negative results from a continuation. Record sufficient alternative routes without pretending all routes are verified.
3. Stage reviewed copies/derivatives only; review names, metadata, content and combinations, including nested packages, examples, URLs and outputs. Do not use the private sender's review notes as a receiver-facing manifest. Do not include secrets or protected evaluations. On uncertainty omit and preserve a safe gap description.
4. Build and verify a local packet. Use actual SHA-256 and member checks. Keep the archive hash/pin independently recorded by the sender. Do not mistake digest matching for source authenticity. Deliver the packet and receiving prompt, not a claim it has been uploaded to another account.
5. Receiver first checks identity, task, evidence and access. Rebind current native permissions and active tool/Skill versions. Read relevant layers only. Record partial results separately, continue ready independent work, and distinguish reported from verified status.
6. Receiver returns a new identity linked to exact base packet, purpose and branch, with observed changes, conflicts, results and open work. Origin reviews delta against both original base and current source state. Keep branches separate; no last-writer-wins or automatic override. See receiving/return reference.

For recurring collaboration, a user-authorized Project/Space/Drive/repository may host a versioned canonical source. A portable packet is still useful for a revision-bound review, independent exposure or recovery. No implicit persistence, syncing or cross-account connector access.

## Integration without duplicates

- Context Continuity retrieves accessible originals; Conversation Context Recovery reconstructs lineage/state. Context Engineering selects the receiver's required context. Do not duplicate those operations.
- Reproducibility Capsule Builder owns the rerun recipe and original inputs; use its evidence grades. Experiment Comparison Contract / FSDP Skill Evaluation owns fair comparison and evaluator separation.
- Artifact Delivery Integrity checks physical deliverables; Long-Horizon Executor owns active workfront, external waits and next execution, not provenance of a copied approval.
- Adaptive Interaction Design owns optional native purpose selection / receiver admission / return preview UI; use multilingual labels and exact scoped action. Never make a UI button a transfer permission or an assertion of execution.
- Source Coverage Cartographer and Operational State Reconciler are useful for actual scope/authority conflicts, not required on ordinary transfers.

PKH is a portable local format and behavioral discipline. It is not BagIt/RO-Crate/PROV conformance, a native account migration, proof of semantic completeness, or causal evidence of improved model performance.
