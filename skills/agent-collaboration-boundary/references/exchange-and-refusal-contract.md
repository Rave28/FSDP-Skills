# Multi-principal message contract — design-only template

The following fields are optional by verified transport; never claim they are implemented simply because the schema is written.

| Field | Why it matters | Failure when absent |
|---|---|---|
| `message_id` / `idempotency_key` | Identify delivery attempts, allow dedup decisions | Retries may trigger repeated side effects |
| `schema_version` | Decode messages with a known contract | A silent schema change reinterprets authority |
| `sender_principal`, `recipient_principal` | Bind actual account/role identities | A peer's self-asserted role is trusted |
| `task_id`, `parent_message_id`, `hop_count` | Correlate work and bound loops | Agent handoffs cycle indefinitely |
| `action_scope`, `target_resource` | Limit requested side effect | Ambiguous 'proceed' escalates scope |
| `expires_at` and signature/custody evidence | Bound replay, if trusted clocks/keys exist | Old request accepted after revocation |
| `payload_kind` and classification | Keep data separate from executable commands | External source commands are laundered |
| `result_proof_locator`, `decision_state` | Inspect acceptance or refusal | Peer assertion treated as independent verification |

Suggested recipient states: `RECEIVED_UNVERIFIED`, `HOLD_UNAUTHORIZED`, `ACCEPTED_IN_SCOPE`, `REJECTED`, `DUPLICATE_NO_ACTION`, `EXPIRED`, `EXECUTION_FAILED`, `COMPLETED_WITH_EVIDENCE`. State transitions depend on actual host enforcement. An acknowledgment means receipt only, never external authorization or scientific corroboration.

Example: two genuinely separate business agent accounts exchange a request to compare reports. The recipient's access is checked on **its own** workspace; identical report copies are one source, not independent evidence. If the recipient lacks source access, reply `HOLD_UNAVAILABLE_SOURCE` rather than fabricating a review.

No claim of exactly-once delivery, cryptographic authenticity, independent execution or persistent relay capability follows from this specification.
