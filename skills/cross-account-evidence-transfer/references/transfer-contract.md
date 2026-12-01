# Portable transfer contract — optional packet structure

Read only when creating a material cross-account/disconnected-project deliverable. Adapt the form to the task; do not manufacture empty files or an archive for a simple answer.

## Minimum fields for a consequential source record

| Field | Semantics |
|---|---|
| `source_id` | Stable package-local identifier, not a claim that global IDs transfer |
| `origin_surface` | Account/project/repo/file/chat/connected source, only as actually known and allowed |
| `source_locator` | Exact accessible path/ref/version or an explicitly nontransferable pointer |
| `original_time` / `recorded_time` | Distinguish event/experiment time from summary/receipt time where known |
| `source_status` | `OPENED_ORIGINAL_BYTES`, `OPENED_TEXT`, `METADATA_OR_SEARCH_HIT`, `SOURCE_REPORTED`, `UNAVAILABLE`, or `EXCLUDED` |
| `hash_sha256` | Only from exact bytes actually inspected; empty otherwise |
| `transfer_mode` | `COPIED_ALLOWED`, `SANITIZED_DERIVATIVE`, `POINTER_ONLY`, `EXCLUDED`, `MISSING` |
| `reason_or_limit` | Why the item was included/excluded; redaction caveat; permission/version unknown |

## Consequential claim/decision record

Store `claim_id`, `exact_scoped_claim`, `claim_type` (science, operational state, user decision, hypothesis, test report, process lesson), `source_ids`, `assumptions_and_units`, `evidence_class`, `status_at_origin`, `corrections_or_counterexamples`, `destination_recheck`, `downstream_dependency`. Evidence classes may be `LOCALLY_CHECKED`, `ORIGINALLY_RECORDED`, `SOURCE_REPORTED`, `CONDITIONAL`, `UNRESOLVED`, `PROPOSED_ONLY`; use source-specific categories where they already exist. Do not assign proof strength from the filename alone.

## Typical handoff contents (not mandatory for a very small task)

1. `START_HERE.md`: scope, source/date boundary, reading order, status and warnings.
2. `SOURCE_MANIFEST.csv` or `.json`: source identity and portable/access status.
3. `CLAIM_DECISION_REGISTER.md` or `.json`: exact claims, decisions, failures, versions and provenance.
4. `GAPS_AND_EXCLUSIONS.md`: protected omissions, missing originals and unresolved conflicts.
5. `RECEIVER_ADMISSION.md`: recheck rules, destination install/access status and stop conditions.
6. `NEXT_EXACT_STEP.md`: one supported immediate action, distinguished from future optional actions.
7. Optional `originals/`: only authorized and inspected files; do not copy entire account archives by default.

The actual packet's manifest should list exact relative member paths and file hashes when calculated. SHA/CRC proves byte integrity, **not** scientific validity, license clearance, privacy safety or destination authority.
