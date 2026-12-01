# Worked state conflict example (synthetic)

A task `Q-17` has three records:

| Source | Event date | Claim | Evidence limitation |
|---|---|---|---|
| `handoff-A` | T1 | `NOT_STARTED` | Original opened; historical snapshot |
| `test-report-B` | T2 | Unit checks completed; no external environment action | Executed evidence may be source-reported |
| `owner-decision-C` | T3 | `ON_HOLD` pending a new signed permission | Later owner routing decision, not a completed run |

**Incorrect resolution:** Pick `NOT_STARTED` because the ZIP is newer, or declare `DONE` because a test report exists, or infer owner approval to continue from the hold note.

**Bounded resolution:** `task_state=ON_HOLD`, `local_test_status=SOURCE_REPORTED_COMPLETE` unless execution was seen, `authorization=NOT_GRANTED_FOR_NEXT_ACTION`, `historical_initial_state=NOT_STARTED_AT_T1`. One next step may be to recover the missing authoritative source, not to run the blocked action.

Distinguish a change in project priority (which the owner can state) from an independently reproduced technical result (which depends on the relevant evidence). The example is synthetic and does not set policy for any real project.

## Conflict types

- `SOURCE_VERSION_CONFLICT`: copies of a purported source differ.
- `STATUS_TIME_CHANGE`: both records correct at different times.
- `AUTHORITY_DISAGREEMENT`: wrong source treated as governing.
- `TASK_ID_COLLISION`: two branches use the same short label.
- `EVIDENCE_STATUS_MISMATCH`: completion wording exceeds actual checks.
- `MISSING_ORIGINAL`: only a derivative summary is available.
