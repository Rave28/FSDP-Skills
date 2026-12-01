# Foundations — the parts that still apply (G and J)

Fictional training data from W029; for already admitted, nonrevisioned rows. In a revision stream, learn the new selection rule before aggregating the rows.

## G — what does one row represent? (12 min)
An order table has one row for each order: O1 = 60, O2 = 40, O3 = 30 monetary units. The payment table records P1 = 20 and P2 = 40 for O1, and P3 = 10 for O2. O1 and O2 have complete logs; O3 has unknown coverage. Point to the order key and payment key. Explain why two payments may refer to one order. An unmatched payment needs review, not a guessed order identity; a repeated export of P1 is still one payment.

## J — preserve the grain when combining tables (22 min)
Predict the order total before and after joining raw payments. The original total is 130. The raw left join repeats O1: 60 + 60 + 40 + 30 = 190. Instead summarize distinct admitted incremental payments by order before attaching the totals. O1 has 60, O2 has 10, O3 is unknown. The supported payment subtotal is 70; it is not the complete total. In a cumulative snapshot stream, select the applicable admitted snapshot instead of summing cumulative totals.

Practice: two complete jobs have 8 and 6 planned hours. Two distinct entries for the first job report 2 and 3 actual hours; there is no entry for the second. Find the planned total, actual hours by job and the error from a raw left join. Explain orally or in a table.

Feedback after your attempt: planned total 14; actual 5 and verified zero; a raw left join gives 22 planned hours. These conclusions assume stable, admitted records and complete coverage. With revisions, first use the new V rule. If any prerequisite remains unclear, ask for another worked example before continuing.
