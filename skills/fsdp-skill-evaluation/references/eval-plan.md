# Candidate evaluation plan (NOT EXECUTED)

**Phase A / procedural:** 12–16 public prompt cases including 4+ nontriggers; test selection, no duplicate skill calls, no overreach, no false claims. Static validation is NOT real trigger behavior; capture traces on an actual runner before reporting trigger success.

**Phase B / creative:** Hold same actual model and public evidence fixed. Compare strong unrestricted direct with incumbent v1.0 and candidate v1.1 on fresh matched tasks; optional separate axes for no-skill vs router. Blind assess functional primitive/question novelty relative to input, correctness, downstream consequence, and fresh-family transfer; record failures/abstentions, not only successful ideas. Include at least one difficult negative/known-grammar task to expose inflated originality. The paired sample size and uncertainty model are set from pilot variance, not a magical universal N.

**Phase C / retention:** Only with actual available persisted learning, test transfer on different tasks vs neutral/shuffled-feedback control. Don't simulate memory as a measured long-term benefit.

Stop if skill harms output quality/overtriggers, the strong direct does as well or better, source packs differ, holdout is contaminated, or resource parity cannot be established for a causal claim. Retain reversible creative variants under `PROMISING_EXPERIMENTAL` even if not yet tested enough, but do not promote them.
