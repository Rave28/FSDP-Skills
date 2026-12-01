# Later independent application — Withdrawal and conflicting history (F5 / r2)

Fictional exercise. 12 minutes planned. Work independently; you may use the given rule, blank paper, a calculator, and assistive reading/writing tools. Oral or written reasoning is accepted. Do not use the instructor key. The item family is F5 in every locale.

This exercise uses one fictional, authoritative stream of complete-record revisions. Revision numbers belong to a record ID, not to separate hours. All times use the same elapsed-minute clock. Use only observations known at or before the requested cutoff. A valid chain begins with revision 1 as an UPSERT and contains every revision through the greatest admitted number. Identical occurrences of the same revision are repeated evidence. A missing ancestor or conflicting occurrence holds the record unresolved, even if a higher revision is available. A consistent chain contributes its latest admitted state only. A retraction withdraws the observation; a later consistent UPSERT can reinstate it. Apply the event window after selection. An active value of zero is a recorded zero; an outside-window value is excluded, not a recorded zero. In this exercise, unresolved, retracted and not-observed expected IDs leave the complete in-window total unresolved. Report the sum of active hours as a supported subtotal. A complete in-window total is justified only under the supplied exhaustive-ID assumption when every expected record is active or outside the window. This is an exercise contract, not a rule for every real source.

Expected record IDs: K1, K2, K3, K4.
Event window: [0, 10) minutes. Requested information cutoffs: 10, 20.

Supplied observations; fields in order: record ID, revision, known time, event time, hours or retraction.

- `K1` | 1 | 4 | 3 | 4
- `K1` | 2 | 9 | — | RETRACT
- `K1` | 3 | 16 | 3 | 6
- `K2` | 1 | 4 | 3 | 2
- `K2` | 1 | 5 | 3 | 5
- `K2` | 2 | 17 | 3 | 8
- `K3` | 1 | 6 | 5 | 0
- `K3` | 1 | 7 | 5 | 0
- `K4` | 1 | 6 | 5 | 3

For each cutoff, report (V) the state of every expected record, selected revision and value where supported, and the reason for held, late, withdrawn or excluded records. Explain why revisions or repeated occurrences are not additional work. (U) Give the active-hours subtotal, identify observed zero separately from exclusion or uncertainty, state whether the full in-window total is established under the exercise assumptions, and name the missing evidence or appropriate next check. Explain what changes between cutoffs.
