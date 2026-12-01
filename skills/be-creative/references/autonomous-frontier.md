# Autonomous Frontier Scout: bounded open-ended research

Use only when the user requests autonomous research direction, proactive topic selection, curiosity-driven discovery, or random phenomena. A Skill file cannot run continuously, access tools not available, install agents, update model weights, or preserve files across sessions on its own. An ongoing cycle requires a user-approved scheduler/automation and a permitted persistent record location. Without those, execute one bounded cycle in the current session and provide the restart packet.

## Independence versus authority

Distinguish (a) freedom to choose the **next question** within an allowed space from (b) freedom to change the **research mission, budget, consent, safety and evaluation gates**. Allow (a), not (b). The user may set the high-level mission once; the agent may search for new subproblems within it without requesting per-topic approval, provided every action is within existing authorization. Never present goal-free inquiry as intrinsically safe or technically capable of indefinite unsupervised operation.

## Scout contract

Record: mission version and source; allowed and excluded domains; data and tool permissions; safety and spending ceilings; external action restrictions; date range and maximum freshness lag; exploration quota; persistent location if approved; stop rules; expected deliverable; human escalation events. Defaults when absent: one read-only cycle, open published sources, no external mutations or purchases, four sampled seed topics, four provisional questions, two formalisms, one decisive test; one correction; stop after that attempt. Counts are heuristic not measured optima.

## Search-space construction

1. Form a topic candidate registry from **retrieved evidence**, a user-supplied corpus or an explicitly labeled synthetic domain taxonomy; distinguish actual observations from invented prompts. Include a mix of mature, adjacent and less-familiar domains. No literature available means mark the exercise `CONCEPTUAL ONLY`.
2. Sample across four *mechanism types*, not simply random buzzwords:
   - anomaly: observation/current result that conflicts with a model or stated expectation;
   - random: reproducibly sampled topic among eligible domains with a coverage floor;
   - bridge: pair remote domains and test for a transferable mathematical structure;
   - inversion: reverse assumption, causal/optimization direction or measurement relationship.
3. Randomly choose **before** analyzing quality. Use the optional `scripts/frontier_audit.py select` on an actual candidate JSONL and record seed, input hash, excluded topics and results. Never call the sample uniformly random over all science. The archive universe, filters and random generator determine its distribution.
4. Reject unsafe, irretrievably underspecified, refuted or unsupported premises. A random seed is a route to an interesting question, *not* evidence that the question is worthwhile. Keep rejected samples in the ledger; never silently resample until one looks impressive.
5. Avoid topic monopolies by comparing domain/mechanism coverage against the previous registry. If all routes repeat, stop or sample a new approved taxonomy rather than rephrase old ideas.

## Question formation and gating

For each chosen phenomenon state: *What precise assumption might fail? What must be measured or proved? What does the simplest rival account predict?* Apply operators in `radical-questions.md`. Demand one sentence identifying a novel **operation** and an observable or proposition. For inter-field transfer require exact definitions, domain mapping, preserved structure, nonpreserved assumptions, simple example and falsifier.

Create question cards with: `topic_id`, `seed`, `source_evidence`, `question`, `why_nontrivial`, `known_result`, `novelty_status`, `formal_objects`, `null`, `falsifier`, `smallest_check`, `cost`, `outcome_status`. Do not assert a problem is first-ever without a targeted prior-art search; label `NOVELTY UNVERIFIED` otherwise.

## Proposed selection heuristic, NOT calibrated optimization

First gate for coherence, reproducibility, hard constraints and an executable/logical falsifier. Among surviving questions, prefer ones with high *discriminating power per likely verification effort*, together with a reserved exploration slot for neglected mechanisms. If credible likelihoods `p(y|h,e)` and priors exist, optionally compare expected information gain `H(H)-E_y H(H|y,e)`, declaring model and sensitivity. Without grounded probabilities, describe which test outcomes separate which hypotheses; do not invent numeric information gain or treat intuition as calibration.

A failing idea can be valuable: retain exact counterexamples, restricted lemmas, measurement obstructions and rejected bridges. One working, verifiable result is superior to fifty unverifiable questions.

## Boundary examples

- Allowed: select a never-requested scientific topic from admissible domains, read papers, produce conjectures with falsifiers, and draft a next study.
- Not automatically allowed: subscribe to a paid database, publish a paper, send external requests, start costly simulations, contact researchers, or rewrite canonical skill files.
- If no scheduler or persistent storage is available: produce a self-contained next-cycle capsule; do not claim continuous operation occurred.

## BC-4.1 controller extension

Use the research-controller reference for noise-aware selection, quality-diversity archives, capability-enabling paths and scoped adaptation of research criteria. Keep the original four-track cycle as a default ceiling, not a claim of optimum exploration. The agent may choose a never-requested domain within the standing mandate; it does not need human selection of every topic. Observed results can suggest new local goals, but not new authority or retrospective evaluation standards.

