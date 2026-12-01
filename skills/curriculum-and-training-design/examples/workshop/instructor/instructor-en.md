# Instructor guide — answers and release plan

Training example — all records are fictional.

From records to reliable decisions

Give only the lesson packet during teaching, then the independent prompt, and the later prompt after the actual delay. Keep this key with the instructor. If a family was exposed, replace it with a genuinely fresh reviewed family. The one-week interval is illustrative; record actual elapsed time. Accept alternate valid calculations and oral/table explanations. Mark each criterion PASS, FAIL or UNOBSERVED from the actual response.

- G: states the base and child grain/key relationship (including time for snapshots), and identifies unmatched or duplicate records where present.
- J: preserves the base total and obtains each covered child value using the appropriate operation; explains the duplicate-base error.
- U: distinguishes zero from missing, gives the covered subtotal, qualifies the full total and identifies an evidence check.

- If the learner sums the base values after the raw join, isolate the repeated base row and ask which table owns that measure.
- If the learner adds cumulative snapshots, contrast one incremental record with a later total-to-date observation; ask what would be counted twice.
- If the learner treats missing as zero, compare a complete empty log with an incomplete empty log.
- If all criteria are supported, offer a fresh family. Do not infer durable mastery from one attempt.

## F1 / r1

C1 and C2 are unique base IDs; expenses are individual records. Planned total 20; after deduplication a raw left join would give 32. C1 recorded 5, C2 unknown. Known subtotal 5; full total unknown. Check C2 log coverage. The copied E1 is one expense, not two; before removing the export duplicate the raw left join would give 44, and after deduplication 32.

## F2 / r1

Jobs are keyed by job ID; labor entries by record ID, many-to-one. Planned total 10 hours; raw left join would give 15. J1 recorded 3, J2 recorded 3, J3 unknown. Covered subtotal 6 hours; full total unknown. Check the J3 labor-log completeness. No confirmed zero. L4 refers to J9, absent from the base report. Keep its 4 hours as an unmatched exception; do not add it to the matched subtotal.

## F3 / r1

Batches keyed by batch ID; return snapshots keyed by batch ID and time. Planned total 14 books; raw left join would give 21. At t2, B1 returned 5 (not 7), B2 verified zero, B3 unknown. Covered subtotal 5; full total unknown. Verify B3 at t2.
