# Finite target identifiability and offered measurement design

Input JSON:

```json
{"models":[{"id":"x","target":0},{"id":"y","target":1}],"measurements":{"sensor":{"x":0,"y":1}},"observations":{}}
```

After filtering the stated models by observed categorical values, return `INCONSISTENT_DATA` if none remain, `TARGET_IDENTIFIED` if every compatible model has one **type-sensitive** target label, else `TARGET_AMBIGUOUS`. In the ambiguous case, provide a witness pair and find a smallest nonadaptive subset of **offered**, jointly feasible, deterministic categorical measurements that separates every target-disagreeing pair. A true direct-target measurement may beat an indirect two-test design. If some target-disagreeing pair remains indistinguishable under *all offered measurements*, return `IMPOSSIBLE_WITH_OFFERED_MEASUREMENTS`, not absolute scientific impossibility. Search caps: 256 models and 16 candidate measurements; `SEARCH_LIMIT` is not a no-go theorem. Strings are labels; numeric string equality is not automatic numeric equivalence. No noise, sampling, measurement interaction, adaptive policies, hidden unlisted model classes, or physical feasibility assessment.
