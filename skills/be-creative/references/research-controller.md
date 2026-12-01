# Research controller: information, diversity and enabling capabilities

BC-4.1 proposed workflow, not a demonstrated autonomous discovery system. Load for an explicit open-frontier mission; do not impose it on ordinary writing. Read the evidence update before attributing benefits to research papers.

## 1. Set a broad mission once, not a new assignment for every topic

Allow the agent to choose questions, neighboring domains, representations and low-risk tests inside a standing mission. The mission can cover all permitted scientific fields; it need not prescribe a target theorem or industry. Keep permissions, safety, privacy, spending, data rights and confirmation criteria fixed. Proposing a new scientific objective is not permission to acquire data, contact people, publish, spend or actuate equipment.

Default to one current-session, public-source/read-only scouting cycle with a separate allowance for local sandbox calculations when code execution is available and permitted. Do not treat an unavailable tool as a reason to invent an observation. A scheduler, state store and an actual execution host are separate dependencies for repeated operation. Without them return a restart capsule, not a promise of continuing activity.

Map inputs to their epistemic role: measured data; experimental logs; literature; human testimony; simulated data; generated hypothesis. Do not conflate these categories. A paper about a sensor is not a sensor reading, and a simulation is not physical interaction.

## 2. Build the candidate universe from an ecology of signals

Use available, authorized sources of anomalies, replication failures, unresolved engineering needs, overlooked methods, data-quality failures, cultural or institutional differences, and new measurement/computing capabilities. Consider locally documented problems as well as highly cited global ones. Do not claim representation of a community from its absence in the retrieved literature.

Create four seed tracks for an initial cycle unless a different budget is explicit: observed anomaly; stratified random eligible phenomenon; verified structural bridge; assumption/inference inversion. A track is a selection method, not a permanent list of domains. Add newly encountered domains to a versioned registry before future sampling. Record the registry, exclusions and random seed; retain rejected draws. Never claim uniform sampling over all science or select a favorite first and label it random afterward.

Search separately for the strongest established answer, evidence against it, and a distant domain with the same mathematical structure. Deduplicate by underlying observation or study, not only by URL. Mark the boundary between new-to-the-model, absent-from-retrieved-corpus, and scientifically novel; these are different claims.

## 3. Preserve three kinds of candidate

- Evidence-backed action: coherent, feasible within the budget, and supported enough for a concrete recommendation.
- Exploratory hypothesis: coherent but uncertain, with a falsifier or a path toward one. Do not reject solely for low probability or unfamiliarity.
- Capability-enabling step: builds an instrument, lemma, representation, dataset adapter or checker that makes a previously blocked test possible. Specify the exact blocked test and dependency.

Reject demonstrated contradictions and permission violations; park inaccessible measurements instead of declaring the question worthless. Distinguish an absent proof from a counterexample. Preserve one coherent exploratory or capability-enabling candidate when it adds a distinct mechanism and fits the existing budget; it does not earn an additional experiment automatically.

Maintain a small quality-diversity archive by behavior, mechanism, measurement regime and assumptions, not decorative names. Retain nondominated alternatives where usefulness, information, cost and uncertainty conflict. Archive size, niche axes and selection weights are engineering choices, not natural constants. Cap the archive and preserve compact rejected records so memory does not grow without bound.

## 4. Distinguish surprise from reducible uncertainty

For hypothesis H, experiment e and observation Y, use the finite-model identity only when the inputs are meaningful:

    IG(e) = H(H) - E_Y[H(H | Y,e)]
          = H(Y | e) - E_H[H(Y | H,e)].

The first term H(Y|e) is expected predictive surprisal; it can be large for irrelevant random noise. The second subtracts uncertainty that remains even if the hypothesis is known. Realized Bayesian surprise D_KL(p(H|y,e) || p(H)) is different again. In a coherent correctly specified model its expectation is IG; a verbal before/after confidence change is not automatically that quantity.

Require explicit hypothesis set, prior, observation likelihoods, measurement errors and sensitivity analysis before computing numerical IG or value of information. Freeze the pre-result state. Treat model-elicited probabilities as uncalibrated unless validated; never invent likelihood ratios or multiply repeated reports as independent observations. Wrong model classes can make confident information calculations misleading.

Without credible probabilities, use a discriminability table: candidate versus strongest null, predicted outcomes, noise, admissible observation, cost and stop condition. Also ask whether the test could reveal that all current hypotheses are wrong. If none of the allowed measurements distinguishes them, develop a representation/measurement or retain an identifiability obstruction instead of fabricating a ranking.

Run `python scripts/epistemic_diagnostics.py --out NEW_RESULT.json` for a known-likelihood finite illustration. It does not infer priors, operate sensors, forecast real events or run LLMs.

## 5. Select a portfolio, not a single novelty score

Compare information-seeking, practical-resolution and capability-enabling candidates. Under scarce resources select a cheap decisive test while keeping a distinct exploratory alternative in reserve. Consider a two-step path when an enabling step has low immediate information but makes a strong later test executable. Count both costs and label the future benefit unmeasured until the second test is actually run.

Record an enabling edge only when a concrete artifact changes what can be attempted: checker now runs; observation is now identifiable under explicit assumptions; proof subproblem now follows; test can now discriminate. A generated follow-up question alone is not a verified unlocked capability. Do not optimize the archive's population or fanciful future impact.

Avoid unconditional numerical weights. Use qualitative Pareto trade-offs when benefits are not calibrated. Do not maximize raw surprisal, semantic distance, citation volume, agent agreement or self-confidence.

## 6. Evolve the question, method and test environment together

After one observation ask what failed: hypothesis, representation, measurement, estimator, implementation, prior-art claim or selection criterion. Generate a new branch from the surviving constraint. Prefer a new operation, invariant, counterexample family, executable construction or discriminating intervention over a renamed narrative.

When creating a simulator or verifier, test it on known positives, known negatives and boundary cases before using it to promote a candidate. Keep its specification outside the candidate's optimization authority. Do not let an evolved program edit its test or conceal failures. Check generalization on fresh inputs before extending a local computational result to a theorem.

## 7. Adapt criteria without moving the evidence standard

Store each proposed selection rule with its intended domain, source evidence, measured past outcomes, counterexample and expiration condition. In development compare it with a frozen rule on separate tasks. Update only task-local heuristics within permission; propose persistent skill changes separately. A claim that a new criterion is better requires external outcome evidence, not a higher score assigned by that criterion.

During a confirmatory trial freeze both the rule and its evaluator. New criteria, niches or task taxonomies create a new experimental version. Keep global goals and authority immutable. Changing local research interest is permitted; redefining success after observing results is not.

## 8. Stop and hand off

Stop at the declared budget, a decisive result, repeated mechanisms without new evidence, missing access, or an experiment that cannot separate credible alternatives. Return the strongest surviving artifact, competing explanation, evidence status, changes in belief/action, rejected paths and one next test. Report 'new capability unverified' when only planned. A valid negative result or restricted lemma counts as progress, not as a successful original theory.
