# Updating a report without discarding valid knowledge — V and U (24 min)

All examples are fictional. This bridge revises the W029 workshop using the W035C complete-record revision contract. The old rules for grain and aggregation still apply to the admitted rows. What changed is which rows may enter the report, and when an apparently empty or corrected record supports a conclusion.

In W035C, both the original and revised maintenance reports show four completed, three open and one unresolved case out of eight. Yet the case IDs requiring follow-up changed. An unchanged total is not a proof that the old action list is still right.

## V — select the correct record version (14 min)
This exercise uses one fictional, authoritative stream of complete-record revisions. Revision numbers belong to a record ID, not to separate hours. All times use the same elapsed-minute clock. Use only observations known at or before the requested cutoff. A valid chain begins with revision 1 as an UPSERT and contains every revision through the greatest admitted number. Identical occurrences of the same revision are repeated evidence. A missing ancestor or conflicting occurrence holds the record unresolved, even if a higher revision is available. A consistent chain contributes its latest admitted state only. A retraction withdraws the observation; a later consistent UPSERT can reinstate it. Apply the event window after selection. An active value of zero is a recorded zero; an outside-window value is excluded, not a recorded zero. In this exercise, unresolved, retracted and not-observed expected IDs leave the complete in-window total unresolved. Report the sum of active hours as a supported subtotal. A complete in-window total is justified only under the supplied exhaustive-ID assumption when every expected record is active or outside the window. This is an exercise contract, not a rule for every real source.

Expected record IDs: A, B, C.
Event window: [0, 10) minutes. Requested information cutoffs: 10, 15.

Supplied observations; fields in order: record ID, revision, known time, event time, hours or retraction.

- `A` | 1 | 3 | 2 | 4
- `A` | 2 | 12 | 2 | 1
- `B` | 1 | 5 | 4 | 3

Before comparing totals, mark which observations are available at each cutoff. At minute 10, A contributes 4 and B contributes 3; C has not been observed. At minute 15, A contributes 1 rather than 4; B still contributes 3. A's two revisions are not two separate increments. Preserve the original report as a report made with earlier information.

## U — qualify the result after selection (10 min)
The supported subtotals are 7 and 4, respectively. The full total is unknown at both cutoffs because C is unresolved by the supplied evidence. Do not turn C into zero. Notice the difference between a genuine observed zero, a record not yet observed, a retracted observation and an event outside the reporting period. A change to the rule calls for a new check of this distinction, not repetition of every old lesson.

Practice before reading the feedback:
Expected record IDs: P1, P2, P3.
Event window: [0, 10) minutes. Requested information cutoffs: 10.

Supplied observations; fields in order: record ID, revision, known time, event time, hours or retraction.

- `P1` | 1 | 3 | 2 | 2
- `P1` | 2 | 8 | 2 | 5
- `P2` | 2 | 8 | 4 | 4
- `P3` | 1 | 4 | 3 | 0

Determine the state and hours of each record, supported subtotal, completeness and what evidence is missing.

Feedback after your attempt: P1 is active with 5 hours; P2 is unresolved because revision 1 is missing; P3 is active with a recorded zero. The supported subtotal is 5. The complete total is unknown; obtain the missing P2 history. Retain your correct aggregation method and change only the treatment of revision history. Ask for help if you need it; the independent tasks use different cases.
