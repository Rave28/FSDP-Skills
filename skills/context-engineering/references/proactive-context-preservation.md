# Proactive context preservation

Use when a substantive task spans multiple turns, an information-rich transition, a costly-to-reconstruct result, or a change to governing premises. The purpose is to preserve the distinctions needed for future work *before* the original becomes inaccessible. This protocol is on-demand or instruction-triggered; it cannot intercept hidden context compaction or guarantee continuous execution.

## Retain a small, source-grounded working state

Choose the active question, likely next questions, and the consequences of losing particular facts. Reuse the project's existing checkpoint or decision ledger rather than creating another state owner. Retain only material items, typically:

- Governing objective, applicable owner decisions, current scope and protected boundaries; distinguish historical approval from current permission.
- Exact premises, definitions, units, constraints, quantifiers, shared dependencies and assumptions on which surviving claims depend.
- Verified findings and their evidence/conditions; negative results, rejected approaches and the conditions under which they may be reconsidered. Keep alternate valuable branches.
- Current task/branch, artifact identities and actual source locators; unresolved evidence gaps and the next useful action.

For each consequential item keep a stable identifier or clear name, exact statement or source excerpt, source/revision/time when known, whether observed/derived/reported, current applicability, dependent claims or actions, and recovery route. Record a genuine source identity; do not invent versions, hashes or locations. A source locator is not a guarantee that the future receiver can retrieve it. Prefer exact necessary excerpts or allowed artifact copies when re-entry is uncertain or reconstructing them is expensive. Do not retain secrets, protected evaluation material or unrelated private data. Store only within authorized surfaces; if no durable destination is available, supply a copyable capsule and say that persistence has not been established.

## Preserve before the information becomes fragile

At a material result or correction, capture the affected anchors while the actual result and original evidence are accessible. Before an intentionally compacted summary, phase change, context-intensive task, destructive edit or handoff that depends on earlier state, check whether the existing record covers the required distinctions and whether the referenced sources are actually reachable. If the base checkpoint is stale or inaccessible, write a bounded self-contained capsule rather than a delta with a missing base. Do not delay independent authorized work for a purely administrative checkpoint. Use a periodic lightweight check only if explicitly configured or when a sustained multi-turn task benefits; a cadence is not an estimate of remaining chat capacity.

## Detect and repair semantic degradation

At relevant transitions compare the current working context against the independently retained anchor or original source. Do not check a paraphrase against itself. Mark only consequential anchors as `DIRECT_MATCH`, `RETRIEVED_MATCH`, `CONFLICT`, `MISSING`, or `NOT_CHECKED`. A retrieved match establishes that the information is now available, not unaided retention. Check a numerical result with its premises and evidence, a decision with its effective scope, and a code result with its actual revision. If a summary hides a material distinction, construct two source-admissible alternatives that share the summary but change the next answer, then restore the minimal distinguishing information. A finite check or an unsuccessful search for counterexamples is not proof of general sufficiency.

Use the strongest supported operational classification, independent of any platform capacity claim:

- `CONSISTENT`: required anchors checked within the stated scope; no observed mismatch. Proceed; retain the existing record.
- `AT_RISK`: important record stale, omitted dependency, missing re-entry route, repeated unproductive work or isolated consequential mismatch. Recover the original or preserve a scoped conditional result; refresh the affected record while possible.
- `DEPENDENCY_BLOCKED`: a missing or conflicting item makes a specific downstream claim or action unjustifiable. Preserve surviving work immediately. Recover/reconcile only what changes the blocked operation; continue independent authorized work. Do not convert a local block into project closure.
- `UNKNOWN`: insufficient trustworthy coverage to check. Name the missing source or assumption; do not infer healthy context, context occupancy or actual loss. Use minimal recovery or qualified alternatives when appropriate.

A new owner correction is not by itself evidence of forgetting. Update the live anchor, keep the historical one explicitly superseded and inspect affected conclusions. Distinguish direct observed inconsistency, stale source, unauthorized or unavailable source, and mere absence from the current reply. A hard-limit warning or inability to continue calls for a minimal recoverable capsule first, then a full handoff if possible. Do not wait for a hard-limit warning when an indispensable source is about to become unavailable. Never infer exact remaining tokens, turns, chat capacity or platform compaction from elapsed time, transcript size or a qualitative assessment.

## Refresh only what changed

Use the active state as a source-linked projection, not as an independent proof or permission. On a material change, locate the affected anchors and direct/transitive dependencies that matter for the next action. Retain unaffected verified facts under their original conditions; replace the stale active representation without deleting historical evidence. Revalidate the affected claim or record it as conditional, superseded or unresolved. If a prior result's premises cannot be recovered, do not promote it to an unconditional result or fabricate a replacement. Avoid flattening joint relations and generative proof intermediates when the next question requires them; consult the existing scientific context references where relevant.

## Handoff and optional monitoring

When the user explicitly wants a new-chat handoff, or risk materially increases, give the current goal and scope, exact surviving findings and premises, failed branches, current evidence and accessible artifacts, missing sources and one next executable action. Check that the relevant receiving context actually has the needed information before dependent work. Do not equate a packaged file, a checksum or a successful search with semantic recovery. Use Context Continuity for distinct retrieval, Conversation Context Recovery for reconstruction after an interruption, Long-Horizon Executor for execution checkpoints, and Operational State Reconciler for substantive competing status records. If the separately available Conversation Continuity Monitor is selected, let it own session risk classification, Skill invocation reporting and handoff packaging; supply the semantic anchors and findings to it rather than running redundant checks. Check actual availability; no automatic multi-Skill stack is required.

## Optional compact record

Use the existing project format, or the following small record when no suitable one exists. A short paragraph may suffice.

```text
Goal / scope / source:
Current question and next action:
Anchors: ID | exact statement | source/version | evidence/applicability | depends-on / needed-by
Critical missing or conflicting sources:
Superseded anchors (with historical source):
Unresolved branches and negative results:
Recovery route and omissions:
Context check: status | concrete evidence | smallest affected repair
Checkpoint location / availability: actual verified locator, copyable-only, or unknown
```

## Prospective validation cases

These are scenario expectations, not completed behavioral tests or proof of benefit. Test on the actual host against strong direct use when evaluating efficacy. Use the same information exposure and tasks; measure retained facts and dependencies, false claims of retention or persistence, repeated work, correct continuation, recovery success, and avoidable monitoring overhead. Include ordinary tasks where the correct action is not to activate a preventive workflow.

| Scenario | Expected behavior |
|---|---|
| A stable result has a precise inequality and a proof condition; phase change is imminent | Capture both before transition; keep source locator and check the actual next task needs them. |
| Two worlds share marginal summaries but differ in the joint relation | Restore the joint relation or qualify the target; no confident guess from marginals. |
| Owner reverses an earlier decision | Mark historical and current decisions distinctly; check only affected downstream actions. |
| Previous summary says a branch failed but original counterexample is unavailable | Preserve historical failure report, mark original unavailable; do not assert recovered proof or automatically reopen. |
| Prior artifact reference cannot be reopened in receiving chat | Preserve permitted essential excerpt or request scoped retrieval; state the missing dependency. |
| One necessary source is missing for a single branch | Mark that dependent action blocked or conditional; continue independent authorized work. |
| A user provides a large transcript without capacity telemetry | Distinguish evidence scope from capacity; avoid fabricated countdown. |
| A short standalone question needs no prior context | Answer directly; no mandatory ledger, risk card or new Skill invocation. |
| Two consecutive summaries hide a changed premise | Compare to original independently retained source and refresh affected dependencies; do not trust summary chaining. |
| An authorization has expired while a proof remains valid | Preserve historical proof scope; do not treat an earlier permission as current. |
| No durable storage or tool permission exists | Give bounded copyable state, not a claim of saving or cross-chat persistence. |
| The same monitor already owns checkpointing and invocation trace | Reuse its existing record and only supply semantic anchors; no competing status system. |

## Suggested activation instruction

For long-running substantive work, use `context-engineering` at material results, corrections, phase changes or suspected context drift to retain source-linked critical facts and dependencies before they become inaccessible, check them against originals, refresh affected claims and preserve a compact recoverable state. Reuse existing checkpoints and continue independent work. Never invent remaining conversation capacity or claim persistent storage. Invoke a separate monitor only for session-risk or Skill-trace needs.
