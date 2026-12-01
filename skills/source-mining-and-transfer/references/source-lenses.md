# Source lenses and functional transfer

Use only the relevant section. This is a repertoire, not a required worksheet.

## Source-specific extraction

| Source | Material anchors | Useful outputs / pitfalls |
|---|---|---|
| Paper or proof | exact result, premises, method, controls, units, limits, data version | mechanism, invariant, rival, failed regime; an abstract is not a checked proof |
| Repository | revision, implementation path, API behavior, tests, dependencies, license | design relation or test idea; README and unrelated green tests do not establish runtime behavior |
| Standard/law | effective version, jurisdiction, definitions, normative vs informative text | requirement or question; no legal/compliance conclusion from a citation alone |
| Dataset/benchmark | sampling, observation units, missingness, transformations, shared origins | new contrast, estimand or failure stratum; multiple derivatives may share evidence |
| Incident/history | event and report times, decision-time information, alternatives | failure pathway or warning opportunity; a narrative is not a causal experiment |
| Conversation or project record | user decisions, source evidence, revisions and failed branches | reusable operation and applicability limits; no automatic authority or access |
| Patent/market material | claim scope, embodiment, evidence, dates, jurisdiction | function or prior-art lead; patent status, novelty and rights need separate checks |

## Claim-level evidence graph

For each consequential proposition, identify the source locator, underlying unit(s), relation to other reports (same, overlapping, distinct, uncertain), and what the source actually observed or claimed. Keep useful details from secondary reports but count underlying evidence only at the relevant granularity. A study can supply several distinct outcomes with shared participants; this is not several independent replications. Do not assign unsupported quantitative independence weights.

## Retain evidence links while searching for unresolved gaps

When a research task has multiple consequential questions or proof obligations, attach retrieved passages or evidence-generating units to the particular questions they may answer. Deduplicate identical source objects when useful, not the question-to-evidence relations. The same source/version may support several distinct questions or contain different relevant passages; a later retrieval of the same URL is not necessarily redundant. Keep newly discovered relations and materially different passages even if the source is already registered. A retrieval hit or an existing citation does not establish that a question is answered: distinguish retrieved, inspected, supported, contradicted, unresolved and inaccessible where those distinctions change the result.

Direct the next retrieval toward a specific unresolved distinction that could alter the requested result (for example a missing premise, exact implementation path, competing mechanism, or relevant version). If several obligations share a source, inspect the useful passages once and link each supported relation separately. Stop when the target has sufficient evidence, a genuinely informative conditional result, or a bounded unresolved gap; reaching an iteration limit or a model's impression of sufficiency does not make remaining questions answered. Preserve material search failures and missing coverage rather than letting successful searches hide them. Do not impose a question ledger or fixed iteration quota on a straightforward lookup.

Example: a project README is retrieved for both dependency requirements and licensing. The first excerpt gives installation dependencies but not the license terms; the second exposes a license section. Retaining only the first result because the URL is already seen loses the second relation. Retain both relevant excerpts and still verify whether the license actually supports the intended use.

## Functional bridge card

1. Original relation and operating domain: describe the relationship, not just a common word or feature.
2. Target need: write a concrete capability or desired consequence. Identify a target-side operation that preserves the relationship.
3. Admission: state what must be true in the target; compare source and target assumptions, information, feasible actions and scale. If useful, construct two target worlds that fit current observations but differ in the intended consequence.
4. Test: find a discriminator, proof obligation, counterexample or conditional derivation. Keep missing empirical validation separate from a logically sound conditional result. If a bridge only preserves observations, do not assert it preserves intervention effects.
5. Reuse: candidate conceptual transfer, permitted material reuse subject to license, or hold. No action authority follows from the source.

## Other useful moves

- Extract a negative result as a conditional obstruction; do not generalize failure beyond its assumptions.
- If sources disagree, compare definitions, regimes, timing, units, dependence and measurement first. Preserve an unresolved contradiction rather than average incompatible claims.
- Reverse-search by function: e.g., suppress common disturbances, preserve an invariant, infer a hidden event, or coordinate commitments. Different mechanisms may serve the same target.
- If the user asks for exhaustive coverage, record the actual searchable corpus and its limits separately. If a target construction is requested, develop it rather than extending search indefinitely.

## Worked development example: nuisance cancellation

Illustrative source law: two synchronized channels are x=s+a and y=s+b, so x-y=a-b. Transfer to two sensors that share common drift only if equal gain and aligned sampling are justified. In the target with x=s+a and y=2s+b, subtracting directly gives a-b-s. If the gain 2 is known, x-y/2 cancels s but changes the desired contrast to a-b/2. This is not an automatic proof of leak detection, clinical classification or any other empirical performance. A real calibration design must identify the physical meaning of a and b and validate the channel relation. When a target has no known gain, the useful output is a calibration/identifiability question, not a fabricated transfer success.

Keep the original deliverable first if mining is a side task. When useful for open invention, record an initial direct candidate before source examples can narrow exploration; optional, not measured superiority.

## Design basis (optional reading, not proof of this skill)

Gentner (1983), structure mapping, https://doi.org/10.1016/S0364-0213(83)80009-3 ; Cochrane Handbook ch. 5, https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-05 ; RAMESES realist synthesis reporting (2013), https://pmc.ncbi.nlm.nih.gov/articles/PMC3558331/ . Adapt the underlying distinctions; do not claim to have performed a formal systematic or realist review when doing exploratory mining.
