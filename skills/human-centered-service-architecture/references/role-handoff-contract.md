# Revision-bound service handoffs

## Use and boundaries

Use this optional serialized design replay when responsibility and information must cross role/channel boundaries and capacity, changed context or a declined transfer can cause an orphaned case. A human participant is not an agent process; the service designer still needs actual consent, accessibility, staffing, lawful policy, feedback and verification. No communication is sent. Record a transfer proposal as a proposal; the sender remains responsible until an admitted receiving role accepts it. A verifier's evidence is an assertion supplied to the model, not authenticated observation or independence from the implementer.

## Input contract

`roles` (1..30): each role ID maps to `capacity` (integer 0..100 open assigned cases at a checkpoint), `channels`, `allowed` field IDs and `required` field IDs (subset of allowed). No implied queue duration or staffing optimization. `cases` (1..100): stable `id`, initial `owner`, non-reused `revision`, current `channel`, accessible `channels`, initially visible `fields`, `disclosure` mapping destination role to permitted field IDs, and distinct designated `verifier`. Every initial visible field must be allowed for the initial owner. Disclosures are revision-specific declared permissions and only field IDs are modeled, never actual sensitive values. Roles and channel allowances stay fixed in one replay. Fields are available context, not proof that records are true.

`events` (at most 1000), serialized and in supplied order. All carry `case`, `actor`, `op`:

| Operation | Additional fields | Effect if admitted |
|---|---|---|
| `offer` | `transfer`, `receiver`, `revision`, `channel`, `fields` | Create a unique pending proposal, retaining sender ownership. Require receiver's channel and all required fields; intersect available context, sender visibility, receiver permission and case-specific disclosure. |
| `accept` | `transfer`, `revision`, `evidence` | Match case, pending proposal, sender assignment and receiver; check current capacity; transfer responsibility and only offered field visibility. |
| `decline` | `transfer`, `revision`, `evidence` | Receiving role declines, sender stays owner. |
| `withdraw` | `transfer`, `revision` | Sending role withdraws proposal, sender stays owner. |
| `revise` | fresh `revision`, new independently admitted visible `fields`, optional new `disclosure` | Current owner updates context; old pending offer becomes stale. New disclosure defaults to none. Never reuse a revision ID. |
| `verify` | `revision`, current `owner`, current integer `epoch`, explicit Boolean `target_met`, `evidence` | Distinct designated verifier records scoped result; only true closes case and releases modeled capacity. A negative result retains responsibility. |

`epoch` starts at 0 and increases on accepted transfer or revision. A case can be re-assigned repeatedly without changing its source revision; a stale outcome for an earlier assignment does not close it. Each acceptance/decline/verification assertion needs a fresh evidence identifier; replayed evidence has no effect, even if the prior event was rejected. The model is conservative: new attempt after a capacity refusal needs a fresh observation. Transfer offers are checked before any simulated transfer. Case fields and role visibility are distinct; a received field list is not the entire case. Revision of context requires a new actual source and lawful admission outside this helper.

Outputs: `cases` with status/owner/current channel/assignment epoch/visible fields, `transfers` with proposal states, and ordered `trace` with loads and pending transfer. `WAIT_CAPACITY`, `WAIT_CONTEXT`, `CHANNEL_UNAVAILABLE`, `NOT_ADMITTED_FIELDS`, `STALE_TRANSFER` etc. are recoverable proposal failures, not completed service or automatic cancellation. `COMPLETED_IN_MODEL` is only a supplied target outcome. Invalid structural input exits 2. Finite input JSON, no network or external tool actions. No cross-process atomicity guarantee, actual access control or legal/policy certification.

## Worked case and receiving contract

Run `python -B scripts/handoffs.py examples/role-handoffs.json`. Specialist capacity is one. A transfers successfully from desk to specialist. B's offer cannot be accepted until capacity is free; B remains owned by desk and can be offered to appeal through an accessible desk route. Neither transfer itself proves completion. Later declared observer outcomes close both cases. A receiving role cannot forward hidden context merely because another destination is authorized to see it. The response contains field identifiers only. For a real workflow hand off the actual source and revision, pending ownership, required but unavailable field IDs, channel, feasible capacity and receipt to the service operator. Use the current external tool contract and actual authority before invoking anything. Preserve the original service obligation if a route is blocked.

Source inspiration: UK Government Service Standard point 3 (updated 2025-12-16), https://www.gov.uk/service-manual/service-standard/point-3-join-up-across-channels ; OpenAI Agents SDK handoffs, https://openai.github.io/openai-agents-python/handoffs/ (documentation inspected 2026-11-29, no pinned SDK release). Adapted patterns: needed online/offline channels, distinct transfer and context filtering. The helper is locally authored and does not implement either external system.
