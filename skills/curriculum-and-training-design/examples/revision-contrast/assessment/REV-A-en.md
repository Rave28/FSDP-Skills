# REV-A / r2

Before summing, select versions known at the cutoff. The sequence must begin at version 1 and be contiguous without conflicting occurrences. Identical versions repeat evidence; a conflict or missing ancestor holds the record unresolved. Latest admitted version replaces the earlier one. RETRACT withdraws its value. After selection apply event window [0,10). Sum active values as the supported subtotal. Under the declared exhaustive-ID assumption the complete total is known only if all expected IDs are active or outside the window. Unresolved, withdrawn, or unobserved expected IDs prevent a complete total. Outside-window value is excluded, not recorded zero.

Expected IDs: A,B,C. Cutoffs 5 and 10. Fields: ID,version,known time,event time,value.

```csv
A,1,2,3,4
A,3,4,3,7
A,2,8,3,5
B,1,3,4,0
C,1,9,6,2
```

Work independently; the rule card and calculator are allowed. At each cutoff report each expected ID state, selected version and value if supported; give the subtotal and whether the complete total is known. Explain recorded zero, exclusion, and unresolved history. Do not read the instructor key.
