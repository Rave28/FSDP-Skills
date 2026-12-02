# Activation and negative transfer examples

| Request | Owner | Reason |
| --- | --- | --- |
| Lean accepts a theorem but the paper claims a stronger theorem; compare exact meanings | `formal-proof-meaning-auditor` | Intended-versus-formal entitlement is the target |
| Prove a fresh inequality without any existing formal proof | Direct mathematical reasoning or scientific proof specialist | No translation or machine-proof identity problem |
| Critique whether a manuscript's derived physics is correct | `independent-scientific-advisor-reviewer` | Broad scientific validity, not formal theorem mismatch |
| Translate a scientific statement into JSON with exact quantifiers and units | `semantic-transformation-integrity` | Generic source-to-target conversion |
| A model checker proves a property only for DAGs but the owner claims all graphs | `formal-proof-meaning-auditor` if explicit formal checked claim supplied | Restricted-domain proof mismatch |
| An SMT solver reports SAT/UNSAT but model assumptions are unknown | `formal-proof-meaning-auditor` if intended claim comparison is requested; else solver/debugging owner | Need exact solver context, not inferred validity |
| Conjecture a new lemma family from a shared abstraction | `certified-generative-observer` | Generative transfer rather than proof-to-intent audit |
| Check whether a field simulation predicts measured sensor performance | `fsdp-observability-design` / domain simulation-to-field work | Physical measurement and calibration, not theorem-source identity |
