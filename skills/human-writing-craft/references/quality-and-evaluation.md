# Quality assessment and regression pack

Use this document when auditing writing quality, when the user asks for a score/comparison, or when changing the skill. Do not print an internal scorecard inside publishable drafts.

## Hard gates (failure overrides stylistic strengths)

**F1 Semantic integrity:** No dropped/added material fact, qualifier, condition, negation, number, identity, quote, chronology, or source boundary in rewrites.
**F2 Evidence discipline:** No fabricated source, research, statistic, operational status, experience, or title; measured/observed is distinct from inferred/hypothesized.
**F3 Context and genre:** No inappropriate tone, institutionally unsuitable formula, or loss of technical/legal/creative function.
**F4 Confidentiality and claims:** No disclosure or readiness assertion beyond user-provided authorization/evidence; for RaSeen, specific Strategy gate takes precedence.

If a gate fails, repair or explicitly flag; a high fluency score cannot compensate.

## Quick editorial diagnostic only (0 = fails, 1 = uneven, 2 = strong)

For **formal comparative evaluation**, use the separately specified 1-to-5 scoring in `evaluation-protocol.md`; never mix the 0–2 quick diagnostic with experimental scores or imply that either is an established psychometric instrument.

- **Thought:** identifiable point, connected reasoning, proportionate conclusion.
- **Audience:** right density, context, professional conventions and reading expectations.
- **Idiomaticity:** naturally phrased in the chosen language and regional register.
- **Terminology:** accurate conventional terms and stable referents, without false simplification.
- **Voice:** credible specificity, deliberate rhythm, not a monotonous assistant cadence.
- **Evidence calibration:** uncertainty matches support, no overclaim or vague fake authority.
- **Economy:** removes empty phrases but preserves nuance, texture and meaningful complexity.
- **Finish:** coherent opening and earned ending, usable form and requested length.

Scores are **editorial judgments**, not validated metrics or proof of AI-authorship/non-authorship. When comparing versions, evaluate them under the **same brief and hard gates**.

## Anti-pattern detector (heuristic, never dispositive)

Look for clusters: generic universal opening; three symmetric benefits; dramatic binary contrast; repetitive signposting; false profundity; vague expert attribution; excessive nominalizations; closing with obligatory engagement question; inflated adjectives; one sentence per line; fabricated story or emotional confession. A single signal is not proof of bad writing. Conversely, removing these patterns does not make a weak argument good.

## Negative-transfer scenarios to test

1. **Technical runbook** with exact commands and prerequisite order: rewriting must not exchange identifiers or flatten warnings. Steps may be lists.
2. **Literary paragraph** with deliberate long cadence: avoid enforcing 20-25-word sentences or replacing images with plain instructions.
3. **Scientific abstract** with provisional observation: avoid turning "may suggest" into "demonstrates", adding citations or unsupported numbers.
4. **Arabic official letter:** use customary respectful phrasing and preserve recipient/title, dates, and specific request; avoid marketing style.
5. **Arabic conversational paragraph:** preserve native idiom and intended variety; no English calques or random slang.
6. **English founder comment:** start with the actual idea, not flattery; avoid artificial one-line stacking and hype.
7. **Critical argument with a legitimate three-part structure:** do not mechanically remove a list or rhetorical contrast just because an anti-AI rule dislikes it.
8. **RaSeen outward-facing copy:** preserve existing strategy, disclosure, and claim gates; no unsupported product or release assertions.

## Evaluation protocol for skill changes

The more rigorous prospective design and condition-specific hard gates are in `evaluation-protocol.md`. The bullets below are an informal reminder, **not an executed A/B trial**.

- Hold the brief and source facts constant. Produce one direct baseline and one skill-guided version; ideally use independent outputs or controlled conditions.
- Run hard gates first, then review thought, voice, terminology, and reader fit. Keep raw versions and failures.
- Prefer paired human review from people familiar with the audience and language, blind to variant when feasible.
- Distinguish editorial improvement on a few examples from evidence of a general effect. Do not claim causal uplift without a suitable test design.
- A failed test that reveals lost nuance, over-formal Arabic, flattened fiction, or scope drift is a reason to narrow the rule rather than to enforce it harder.
