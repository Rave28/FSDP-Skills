# EDAR.1: interaction with an external dependency

Use when a genuine dependent step waits for an observed or identified external operation. Own presentation only; Long-Horizon Executor owns pending state and continuation, and the domain owner verifies results. Read only the appropriate references. Preserve existing 57 patterns, language parity, action integrity and ordinary completion defaults.

## Present a useful waiting boundary

After doing independent ready work, display the smallest useful card: heading, stable gate/task ID, real provider/run/attempt/revision when known, last observed status and evidence locator/time if available, unverified items, and next dependent action. Do not mark verification as complete because a runner finished. Show completed independent work only if actually observed. The user must be able to understand the first view without clicking. Localize the text and control labels, not identifiers or executable syntax. Maintain the active substantive conversation language through short acknowledgments unless an explicit language change is requested.

For a pending run, offer a native host-supported continuation action if available; it submits a specific new user request to verify the exact existing run and resume only if the real gate is admitted and authority remains valid. Include an ordinary status-check alternative if premature completion is possible and it materially helps. If a precise run identity is unavailable, request the missing identity/evidence, not an invented run. If native action support is unavailable, offer an exact copyable text command with the same meaning. Honor protected formats and plain text requests. Do not make an inert mock button look operational. Never wait for a click when the gate is already verified or independent authorized work is ready. If new input says “runner completed”, treat it as a trigger for checking, not as a pass or fresh permission.

## State-dependent meaning

| Observed or reported state | Presentation/action |
|---|---|
| Queued / in progress | Waiting for external result; invite completion signal or status recheck. |
| User reports complete | Completion reported, verification pending; verify exact result now if access exists. |
| Missing access / run identity | Request minimal evidence, preserve wait. |
| Checked failure | Show actual failure and exact diagnostic/repair action. |
| Cancelled / timed out / uncertain submission | Reconcile previous effect; offer lawful recovery, never automatic rerun. |
| SHA or attempt superseded | Explain changed binding; reconcile against current target. No stale success. |
| Exact gate admitted | Continue ready authorized work, no redundant confirmation. |
| Consumer already completed | Show retained outcome if useful; do not replay. |
| Permission missing or revoked | Show relevant constraint and legitimate recovery, not an effect-producing continuation. |

Always consider the consumer disposition as well as provider status. An admitted result with unknown/revoked authority, an unresolved previous effect, or an already-completed consumer is not a fresh ready action. Route those cases to the execution owner instead of emitting a verify-and-continue button that would imply eligibility.

If a stale card is clicked, compare the intended binding with actual current state, retain unrelated progress and unresolved prior effects, and do not execute an obsolete mutation. Never claim background polling, timers, schedules, durable storage, or automatic cross-chat continuation unless separately supported and observed. A user-facing card is not an execution receipt.

## Equivalent localized action examples (illustrative)

Bind `gate=CI-G7`, `task=PR-REVIEW`, `attempt=example/repo#run-100/2`, `revision=abc-example`, `acceptance=REQUIRED-CHECKS-V1`, `consumer=NEXT-REVIEW` to real state before using an example. Do not send these fictional identities as actual actions. The native interaction and its fallback have the same request, including the exact wait identity and all constraints. Preserve user-provided target language in headings and request text.

| Language | Waiting title | Main action label |
|---|---|---|
| English | Awaiting GitHub Actions result | Runner completed — Verify & continue |
| Arabic | بانتظار نتيجة GitHub Actions | اكتمل Runner — تحقق وتابع |
| French | En attente du résultat GitHub Actions | Runner terminé — Vérifier et poursuivre |

The exact continuation asks to recover the current binding, obtain fresh authorized evidence for the identified attempt, verify results/provenance/CI against the existing contract, and continue the exact consumer only if admitted and currently authorized. It does not dispatch, approve, merge or rerun anything by virtue of the click. Apply the same meaning to status checks. “Continue” in context refers to the existing task, not permission to bypass CI. When only an access gap remains, ask for a specific run link or output rather than polling without a source.

## Optional offline projection

`scripts/edar_wait_view.py` returns a textual view/action descriptor for a supplied normalized pending-state record. It does not render native controls or contact GitHub. Its binding fields match EDAR.1: `project`, `task`, `gate`, `target_revision`, `attempt_key`, `acceptance_id`, `consumer_id`. If unavailable, use the evidence-request branch with the known gate ID; never synthesize identities. The locale input is explicit (`en`, `ar`, `fr` or a locale with one of those language prefixes). For other languages use the general language-parity policy and author the equivalent directly. The helper accepts `native_supported`, `plain_text`, `protected`, `independent_ready` (booleans), `state` (`AWAITING_EXTERNAL_RESULT`, `VERIFICATION_REQUIRED`, `SOURCE_UNAVAILABLE`, `BINDING_CHANGED`, `FAILED`, `RECOVERY_REQUIRED`, `ACCEPTED`, `ALREADY_COMPLETED`, `AUTHORITY_HOLD`), and `binding` (object or null), `gate` (stable known identifier). When consuming a Long-Horizon Executor decision, pass its `consumer_action` along with the dependency state: it can override the presentation to recovery, authority hold, stale binding or already completed. If the field is omitted, the caller must already have reconciled the consumer disposition into the supplied state. It projects only a pending/evidence-request interaction. Other states are routed to the relevant owner; independent work, admitted gates and completed tasks do not generate an artificial waiting card. A `NATIVE_ELIGIBLE` descriptor is conditional on actual host support and still requires a real host action. Use the local tests for fixture parity, not as live rendering or behavioral activation evidence.
