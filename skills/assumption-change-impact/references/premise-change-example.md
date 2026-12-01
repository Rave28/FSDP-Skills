# Premise-change example (hypothetical; not empirical evidence)

Old: a model treats per-sensor error bounds as independent rectangles. New: sensors share an unknown common calibration term.

| Downstream item | Actual dependence | Outcome | Why |
| --- | --- | --- | --- |
| Algebraic lemma under independent errors | Explicitly assumes independent errors | ORIGINAL_SCOPE_ONLY | The lemma is unchanged within its old assumptions |
| Proposed sensor threshold guarantee under shared errors | Uses the lemma outside its premise | REQUIRES_REDERIVATION | Joint calibration may change attainable separation |
| Historical sensor design rendering | Uses no calibration assumption | UNRELATED | No verified dependency |
| Later field performance claim | Sources unavailable | UNRESOLVED_SOURCE | No measurement transfer can be inferred |

A verified new-model counterexample would change the second row to `COUNTEREXAMPLE_FOUND`, without invalidating the first row's conditional theorem. Graph edges require citations/locators when consequential. A missing source remains unknown, not automatically invalid.
