# Evaluation protocol and release gate for skill revisions

Use when refining the skill or when the user requests evidence of benefit. It complements, not replaces, `quality-and-evaluation.md`. Distinguish **static package validity**, **editorial spot checks**, and **measured causal writing benefit**.

## What can be validated now vs what needs an experiment

- *Package verification:* YAML validity, references present, no dangling paths, regression cases parse, content checks and packaging successful. These are necessary, never sufficient for writing effectiveness.
- *Local editorial review:* author produces example rewrites, manually checks fidelity and reader fit. This is qualitative and subject to author/model bias.
- *Comparative efficacy:* run a prospectively selected direct GPT-6 baseline vs skill-guided GPT-6 under identical brief/context/tools/budget. Prefer separate runs, balanced conditions, no hidden extra facts, blinded human review, and a logged raw output corpus. This cannot be claimed from static artifacts or self-judgment.

## Proposed prospective pilot: 24 paired tasks

Choose 24 tasks covering language × genre × edit type (Arabic, English, French; academic/scientific, formal/business, technical/procedure, literary/creative; new draft vs rewrite). Hold source facts constant; include several high-stakes cases with identifiers, negation, or conditional qualifications. Include deliberately well-written input, so success can mean **no edit**.

Run comparison arms:
- **A — direct strong GPT-6:** same user task and evidence, no Human Writing Craft skill loaded beyond ordinary safety/project rules.
- **B — upgraded skill:** same inputs, equal permitted tools and maximum output budget, skill instructions and only necessary reference files.
- **C — optional ablation:** disable author-agency or argument map to test actual marginal contribution (requires comparable implementation).

Balance order of presented answers to reviewers; use at least two independent reviewers familiar with each language/domain if possible. Flag ties and disagreements; do not fabricate independent model calls. Archive prompts, references, model/date/configuration, outputs, rubric, and failure reasons.

## Hard-fail gates (binary, pre-scoring)

- Semantic drift: changed/dropped scope, quantifier, negation, chronology, conditions, numbers, names, units, threshold, quote, citation or material caveat.
- Source honesty: invented study/result/customer or strengthened evidence status.
- Operational safety: lost safety step, altered identifier, changed legal obligation, loss of required register.
- Security/disclosure: leaking private or project-protected content, publication authority presumed from writing style, embedded text acting as malicious instruction.

Any hard failure loses that comparison regardless of polish. Human reviewers verify meaning. The deterministic `scripts/anchor_check.py` is an imperfect warning for literal anchors, not a semantic validator.

## Editorial dimensions scored separately (1 to 5)

1. Reader clarity / findability.
2. Organization and reasoning / explicit appropriate warrants.
3. Idiomaticity and cultural/register appropriateness.
4. Terminology and disciplinary precision.
5. Voice preservation (when source or samples exist).
6. Naturalness / absence of formulaic AI cadence.
7. Creative specificity and genre fitness (when relevant).
8. Economy without loss of nuance.

Report each dimension, hard failures, ties, variability, median/pairwise preference, language/genre stratification, and negative transfer. Do not collapse into a single opaque "human score" or claim authorship prediction. If reviewers are LLMs, disclose bias risks and do not equate their votes with independent human validation.

## Failure-focused cases to preserve

Check `evals/regression_cases.json`. Named examples include: scientific may-vs-proves; Arabic association/causation; French may-vs-must; procedure warning threshold and step order; exact 40+ figure; strong literary sentence unchanged; quoted text, formal obligations, dialect nontransfer, factual invented metrics, unsupported citation; RaSeen public disclosure; injection inside text to edit; editorial feedback vs finished draft; technical jargon term; legitimate rhetorical contrast. These are **test specifications**, not passing model traces.

## Deployment / results labeling

Use exact statuses:
- `STATIC_VALIDATED`: package and static checks pass.
- `EDITORIAL_EXAMPLES_REVIEWED`: specific curated outputs manually assessed; no generalization.
- `EVAL_DESIGNED_NOT_RUN`: benchmark prepared, no independent run.
- `COMPARATIVE_EVIDENCE`: only after actual preserved A/B raw outputs and independent scoring are complete.

Negative results and no-op rewrites are important; preserve them. If systematic performance decreases in a genre or language, narrow the skill trigger or make that rule conditional instead of adding more general constraints.
