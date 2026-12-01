# Project recovered context for a specific consumer

Use only when a source-bound recovery report must feed a consequential next task and partial history, stale records or dependencies may change the answer. A recovered value is not automatically a sufficient premise or current authority. Independently establish the receiving question and current scope first; distinguish the task's needed distinctions from the producer's available record set. For ordinary work, read the necessary evidence and reason directly.

## Select a closed slice rather than copying a report

Conversation Context Recovery can report exact source spans, current declared slots and gaps. Retain only the slots required by the receiving operation and their actual transitive dependencies. Include the current governing rule and any counterexample if the operation consumes them; do not infer that omission is safe just because a slot is unknown. A previously verified value before a gap is historical, not a replacement for an unresolved current slot. Distinct current authority and external dependency admissions must have their own reviewed source bindings. A source-reported annotation remains source-reported even if its bytes match.

There are two different results: (a) a current, exact selected record packet and (b) a reviewed sufficient property which may survive a changed source. For (a), equal numeric/text values with different event identities are distinct. For (b), use the existing revision-aware retained-support operation with the actual sufficient premises; do not force a historical receipt to match a new input. Neither result proves semantic sufficiency merely by passing a hash check.

## Optional finite adapter

`python -B scripts/project_recovered_context.py CONTRACT.json REPORT.json --contract-sha256 PIN --report-sha256 PIN`

Both pins are independently captured canonical typed-JSON digests (SHA-256 of UTF-8 JSON, sorted keys, separators `(',', ':')`, `ensure_ascii=False`, `allow_nan=False`). Use the actual admitted output of `recover_projection.py` v1 or a faithful bounded report under that explicit schema; never manufacture a report or compute a pin from a convenient substitute and call it an independent admission. The caller checks real source applicability, authority, meaning and permissions. The adapter checks declared fields used by the selected projection, not the full authenticity or completeness of the producer report.

Contract:

- `schema_version`: 1; `consumer`: a stable receiving task identifier.
- `scope`: exact `project_id`, `branch_id`, `target_segment`, integer `target_through`, `goal_revision` independently established for the current task. Even a valid older report needs explicit current admission or fresh recovery, not automatic scope rewriting.
- `required_slots`: nonempty distinct roots.
- `admitted_slots`: map of allowed root/dependency names to `{event_sha256, allowed_evidence}`. The event pin is an independently known exact digest, or null when the consumer genuinely permits selecting the reviewed current record. Allowed evidence is a nonempty subset of the producer's declared evidence labels. Include every necessary dependency; an undeclared dependency does not authorize a wider disclosure. An allowed slot not reached from the roots is not copied.

The adapter follows `requires` links to exact current records, checks the slot/record typed content, declared evidence, source and event anchors, and refuses cycles, withdrawals, gaps, changed identities or missing admitted dependency slots. It never falls back to `last_verified_record`. Return `DECLARED_PROJECTION_READY` (exit 0) only for the selected declared closure; `REVIEW_REQUIRED` (exit 1) with no usable packet on a failed required binding; invalid input exits 2. The result has the input pins, selected packet, and `payload_sha256 = SHA256(canonical packet)`. The packet includes the receiving contract digest, exact scope, root names and selected typed values/locators/record and dependency identities. The report digest is retained outside the packet: a change solely to unrelated historical data need not invalidate the selected packet. Changes to source/event identity, scope, selected values or contract do invalidate it. Do not remove those bindings for convenience. This is not a redaction tool; selected values and locators can still be private. Keep within the actual permitted destination.

For a real Long-Horizon Executor handoff, first review the actual receiving property and admission; the independently checked local output may discharge only the explicit projection-formation contract, not correctness of the scientific claim, a model's use of context, actual authorization or completion of its consumer. Bind the selected packet digest to the exact dependency input in `workfront.py` (or the current ordinary task record), not the entire historical report digest. Use the existing task-state owner, not another state store. The projection and the workfront tools do not execute the next action.

## Discriminating example

A parent writes goal A and method m1 before a fork, then changes goal after the fork. The child has an unobserved span, a later full write m2, and a derivation d2 consuming that exact m2 record. Current governing rule R and a checked artifact may be independently admitted. A consumer requiring d2, m2 and R can use that selected closure if its own semantics establish sufficiency; the historical goal remains unresolved. A consumer needing the missing current goal cannot proceed from the old goal. Replacing m2 by an equal-valued event changes the exact derivation dependency; a stale d2 must not be retained as current. An unrelated authorized direct task remains feasible. Use these distinctions, not a mandatory controller stack, to resume work.

Source lineage: gap-aware recovery (Conversation Context Recovery 1.3, W037A), lineage-aware context and retained-support (Context Engineering 2.2/2.3, W037C and V1.4a EV01), workfront consumer payload binding (Long-Horizon Executor 1.8), and the historical wrong-target handoff correction recorded in the 2026-12-01 development-history notes. The optional adapter and tests are new local W02A development; no native behavior experiment or measured improvement follows.
