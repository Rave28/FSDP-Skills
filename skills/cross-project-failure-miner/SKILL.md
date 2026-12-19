---
name: cross-project-failure-miner
description: 'Plain language: compare failures or stalled work across several projects to find the repeated pattern and what to change next time. Analyze two or more distinct workflow failures, corrections, or stalled episodes across projects, teams, sessions, or versions, or conduct an explicitly requested historical failure-pattern survey. Recover grounded failure mechanisms, effective or unresolved corrections, recurrence conditions, and safe transfer boundaries in provenance-linked pattern cards. Use when the question is what repeated operational experience teaches across contexts. Do not trigger for debugging one current bug, grading one agent''s Skill use, reviewing a single assertion, or merely summarizing history.'
---

# Cross-Project Failure Miner

## Task and authority boundary

Extract **transferable failure mechanisms** from historical workflow evidence, without treating recurring descriptions as recurring independent failures. This is a retrospective analysis tool, not an incident responder, Skill evaluator, debugging engine, skill installer, project-state authority, or autonomous memory updater. The user's current outcome controls; do not mine the full account to enrich an unrelated simple task.

## Inputs

Accept an identified episode set or a bounded historical discovery request: projects/scopes, incident records, dates, original source locators and versions, expected outcomes, observed deviations, corrections and their observed status, plus any protected material and permission restrictions. Retrieve accessible records only; if the requested corpus is broad or exhaustive, use `source-coverage-cartographer` for a **separate coverage inventory**. Do not assume access to all chats or connected accounts.

## Method

1. **Establish individual episodes.** Assign stable local IDs. Capture project, timeframe, target, observed event, source identity/version, direct original opened or summary only, and independence from other episodes. Hash-identical archives, duplicated reports and retellings of one incident count as **one** event. Report episodes inspected and sources consulted separately.
2. **Separate observation from interpretation.** Record the expected workflow, observable departure, consequence and available correction. Distinguish `DIRECTLY_OBSERVED`, `SOURCE_REPORTED`, `OWNER_REPORTED`, `INFERRED`, and `MISSING`. Do not promote a proposed fix to an effective correction without evidence of its outcome.
3. **Cluster by causal mechanism, not vocabulary.** Look for repeated input-to-failure pathways (e.g., stale state selected as current; tool absence inferred as successful action; changed assumption silently propagated). Distinguish shared symptoms from distinct root causes. Record the strongest rival explanation and gaps that could reverse the diagnosis. Avoid claiming statistical rates from a convenience sample.
4. **Construct conditional pattern cards.** Each card identifies preconditions, failure mechanism, observed consequence, bounded correction, evidence grade, countercase, and a precise trigger for future use. Keep useful negative knowledge and successful direct paths; do not demand that every episode end in a novel Skill.
5. **Transfer selectively.** For each proposed use in another project, map the source mechanism to target objects, applicable invariants, failure conditions and local authority. Treat transfer as `CANDIDATE` until target evidence supports it. Do not expose private implementation details or convert lessons into permission to change external systems.
6. **Return a small portfolio decision.** Classify `REUSE_AS_REFERENCE`, `ROUTE_TO_EXISTING_OWNER`, `PROPOSE_NEW_CAPABILITY`, `HOLD_UNVERIFIED`, or `NO_GENERALIZATION`. If a cross-Skill ownership change is relevant, offer the cards to `skill-library-governor`; if adoption of a useful prompt operation matters, offer a short cue to the relevant research owner. Never self-install or automatically edit a Skill.

## Deliverable

Provide a concise **episode register** (`episode_id`, project, dates, expected/observed, source_locator_version, source_opened, evidence_class, correction_status) and **failure-pattern cards** (`pattern_id`, distinct_episodes, shared_mechanism, rival_explanation, trigger, recommended_correction, applicability_boundary, countercase, source_refs, disposition, next_discriminator`). State the explicit inspected-source denominator or why it is unknown. If there are no independent recurrences, report one incident and an unconfirmed hypothesis rather than a replicated pattern.

Read [pattern-card format and examples](references/pattern-cards.md) only when writing a reusable catalog. Read [routing and nontriggers](references/routing-cases.md) when ownership is disputed.

## Nontrigger, failure and composition

- One reproducible failing test or runtime exception -> `debugging-and-error-recovery`, not historical mining.
- A complaint that a particular Skill skipped an instruction -> `skillcoach`; a Skill trigger-rate audit -> `skill-optimizer`.
- Determine which conflicting historical status currently controls -> `operational-state-reconciler` if available, otherwise the domain state owner. A failure pattern must **not** decide the current execution lane.
- Trace whether a scientific claim is actually supported -> `evidence-claim-lineage` or its domain verifier.
- Rewriting a project roadmap or changing RaSeen/REFLEX/FSDP authority is outside this Skill. For FSDP, preserve frozen studies and distinguish valid scientific outcomes from method superiority.

**Characteristic failure:** Three handoff files repeat the same original failed run. Counting them as three independent incidents creates false recurrence; correct the denominator and label any proposed generalization as provisional. A second failure with the same symptom but a different cause must not be forced into the same card.

## Dynamic relevance

Revisit a card only after new evidence, a changed source, an owner correction, a counterexample, or a repeated real workflow failure. State what changed and which proposed response it affects. Retain original versions and rejected explanations. This Skill produces suggestions in the current turn; it does not monitor projects in the background.
