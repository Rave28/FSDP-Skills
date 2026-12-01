# Evidence-grounded postmortems and bounded self-improvement

Trigger after a real outcome, failed code check, verified contradiction, missed source, forecast resolution or user correction. Do not invent an event to create a lesson. Self-reflection **without reliable external feedback** may degrade performance; prefer programmatic checks, retrieved primary evidence, observed user correction and independent reviewer findings.

## Postmortem card

Record: run ID/time and skill revision; question and predeclared acceptance; decision that was made; data and sources used *then*; observed outcome; source of outcome; difference from forecast; mechanical vs semantic failure; leading explanation and alternative explanations; small local change; which regression case tests it; whether the lesson is still supported on untouched cases; review/expiry date. Preserve failed candidates, evidence hashes and original forecasts. Do not rewrite history to make the outcome look predictable.

## Failure taxonomy

- retrieval: missing/stale source, fabricated citation, misleading abstract;
- framing: false or untestable research premise, selection bias, shallow analogies;
- mathematical: incorrect quantifier, sign, domain, proof gap, invalid transported theorem;
- measurement: mislabeled data, leakage, noisy estimator, unexamined confound;
- selection: per-case cherry-pick, wrong comparator, optimizing superficial novelty;
- execution: tool failure, unverified code, unavailable observation;
- forecasting: incoherent event, uncalibrated probabilities, untracked base rates;
- governance: goal drift, unapproved external action, claim promotion beyond evidence.

## Learning action

1. Identify ONE verified local error (not a personality story), and a counterfactual alternative that would plausibly have prevented it.
2. Fix the corresponding *process instruction or one task artifact* only where authorized; never silently rewrite the active installed skill or frozen benchmark.
3. Reproduce the original failure, then confirm the correction on similar but different cases. Report positives and regressions at matched total cost.
4. Keep unresolved causal attribution `UNCERTAIN`. A no-op is legitimate if the evidence does not distinguish causes.
5. Promotion requires a separate independently reviewed skill change with provenance, exact diff, version and held-out confirmation. A successful postmortem does not retrain model parameters.

## Drift protection

Do not let the agent create an ever-growing list of rules based on its own subjective ratings: such additions often increase complexity and overfit. Compact overlapping lessons; mark them as local versus general. Each lesson must have an observed trigger, scope, counterexample, test, and rollback/removal condition. Re-evaluate stale lessons when the model/tools or domain changes. Stop repeated self-revisions without new independent feedback.

## BC-4.1: distinguish learning from memory confabulation

Maintain three separately labeled layers: immutable observation/log; causal interpretation with alternatives; proposed procedural lesson. A fluent explanation of a failure is not its established cause. Use a discriminating rerun, instrumentation or matched intervention when available. Otherwise keep the cause unresolved and the lesson quarantined. Treat successful outcomes with the same discipline: luck, leakage and weak comparators can mimic good methods.

Record the earliest observed divergence from the specification, the smallest change addressing it, the regression test and a fresh transfer case. A repaired output is local recovery; a validated reusable lesson requires success outside that exact case. Preserve failed repairs and unchanged outcomes. Add scope, evidence link, expiry/invalidation conditions and rollback instructions to authorized memory. Do not turn an untested story into a global instruction.

For claims of learning from outcomes use true, permuted and no-feedback controls as defined in the longitudinal evaluation. Trace feedback -> state -> action -> checked outcome; do not score private reasoning or count mere mentions of feedback. Match resource and information access. Remove or quarantine lessons contradicted by subsequent evidence. Installing a skill or writing a lesson does not update model weights.

