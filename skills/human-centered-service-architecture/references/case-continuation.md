# Case-bound continuation (reader-exposed v1.3 operation, reconstructed local implementation)

Consume admitted current case and scoped effect observations; do not rerun `handoffs.py` or the recurring-workflow replay merely to reconstruct an effect. The helper is read-only and does not authenticate either input. `examples/continuation.json` supplies the original reader-visible synthetic input.

## Input
- `intent`: case_id, revision, stable effect_key, exact payload binding and unique required_fields. Scope independently of effect record. A channel change must not mint another logical request key.
- `case`: current case id/revision, owner, nonnegative epoch, channel, permitted channels, fields, owner_visible, status OPEN or COMPLETED_IN_MODEL. Visibility subset is not a permission grant.
- `observation`: case_id/revision and ready fields. A stale observation does not establish readiness. `history_complete` is an explicit admitted assumption, not inferred from missing entries.
- `effects`: only the scoped key or empty map. Record state PREPARED/IN_FLIGHT/UNCERTAIN/APPLIED/ABSENT, revision, payload, idempotency_verified, seen_revisions. ABSENT requires upstream quiescence; APPLIED needs admitted authoritative evidence.
- `access`: available channels, roles with admitted channels and operations lookup/submit/recover, candidate role/channel pairs, and optional pending transfer. Pending has case, sender, receiver, revision, epoch, channel, status and transfer ID. Availability is not capacity acceptance.

## Output
Bind result to case/revision/owner/epoch. Report ready/missing only for visible required fields; outside_view_count derives from intent, not private master-record enumeration. Disclose even that count only where permitted. Do not include hidden field values or names. This is not access enforcement.

- Complete history and no record: PREPARE. Matching PREPARED or quiescent ABSENT: SUBMIT if context and access ready. Older un-applied revision: REPREPARE only for new revision identity. Recover missing visible context only with admitted recover permission; otherwise `REVIEW_CONTEXT_ACCESS` is an advisory review, not a disclosure or permission grant. Required fields outside the admitted view also need access review; never name them.
- IN_FLIGHT/UNCERTAIN, incomplete history, reused revision or conflicting payload: LOOKUP_STATUS if available. RETRY_SAME only for matching uncertain effect, complete history, verified idempotency, ready context and submit access.
- Matching APPLIED: SHOW_RECEIPT. Older APPLIED: REVIEW_AMENDMENT. Independent completed case: SHOW_COMPLETION; retain unresolved effect history and lookup.
- Current matched offer at an available destination: WAIT_HANDOFF, otherwise REVIEW_HANDOFF. An open service with matching APPLIED receipt and unavailable assigned channel still admits alternative handoff proposals; no new submission follows. REQUEST_HANDOFF is a candidate, not an accepted handoff. Old owner remains responsible until upstream acceptance.
- No local operation: WAIT_CHANNEL or REVIEW_WITH_OWNER. No status projection grants authority, submits data, authenticates an effect, guarantees concurrency safety, or establishes actual accessibility/completion.

Run the example and `python -B -m unittest discover -s tests`. This is a serial declared model of one case and one logical key. Use the native tool, its current permissions, and the appropriate handoff/effect owners before any real action.

## Source-preserved operational boundaries

Keep the receiving intent independent of any receipt; a payload digest establishes byte binding, not semantic correctness. Consume admitted role-handoff and effect-history observations rather than automatically replaying those owners. The input may contain a more sensitive master record than the output; do not send it to another role merely because the helper can read it. Never expose unseen values, names or digests; disclose even the outside-view count only where permitted. A required field declared ready is preparation evidence, not legal acceptance or authenticity. A wait is not completion. Freshness and permissions must be rechecked at the action boundary. A direct workflow using the same contracts is valid for routine recovery. The projection cannot establish real concurrency, event delivery, cancellation or amendment execution, human comprehension, or live availability.
