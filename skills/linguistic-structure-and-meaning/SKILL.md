---
name: linguistic-structure-and-meaning
description: >-
  Construct and discriminate linguistic structures and semantic readings when
  syntax, attachment, morphology, reference, scope, negation, modality or
  discourse context changes meaning. Use for explicit grammar analysis,
  ambiguity witnesses, compositional meaning, quantifier-scope countermodels,
  language-aware formalization and meaning-preserving alternative phrasings.
  Separate grammatical possibility, semantic interpretation, pragmatic preference,
  speaker intent and actual use. Not routine translation, ordinary copyediting,
  author identification, automated intent diagnosis or a universal language parser.
---
# Linguistic Structure & Meaning v1.0

Identify the actual phrase, language/variety, context, desired distinction and task. Preserve original form and uncertainty; do not force an English grammar onto another language. Distinguish a possible reading from the speaker's intended one and from the dominant interpretation in a particular context.

## Construct the meaningful ambiguity

- Analyze segmentation, lexical category, morphology/agreement, constituent and dependency structure, attachment, coordination, reference and ellipsis where they matter. Derive genuinely distinct structural parses that account for the same observed form. Check constituent evidence and actual usage rather than treating a grammar's failure to parse as ungrammaticality. For a supplied small grammar use an exact chart parser and explicit parse witnesses; a parse count is relative to that grammar, not a count of all possible meanings.
- Build semantic readings with typed roles, event participants, quantifier/negation scope, modal strength, tense/aspect and deictic/reference dependencies. Maintain shared entity identity and distinguish existential from universal, distributive from collective, permission from obligation, and literal from pragmatic implication. If two readings yield different actions or truths, construct a minimal context or finite relational countermodel separating them. Do not assume every syntactic derivation has a distinct interpretation or that equivalent readings exhaust the original.
- Construct reformulations preserving the chosen anchors while removing the particular ambiguity, or preserve deliberate ambiguity if the user wants it. Provide parallel phrasings for unresolved readings rather than silently selecting one. For multilingual work account for grammatical gender/number, aspect, register, definiteness and culturally/contextually dependent meaning; a literal gloss is not automatically idiomatic or equivalent. Use attested grammar/source evidence when a real language claim is uncertain. Do not infer private intentions from wording alone.
- For mathematical, scientific or contractual wording, expose how alternative scopes change the feasible worlds and actions. Verify that any clarified formulation expresses the original intended obligation rather than changing it. Distinguish linguistic interpretation, formal logic, legal authority and real-world practice.

## Executable operation

Read [grammar and scope contract](references/language-contract.md). Run `python -B scripts/language.py examples/attachment.json` for exact binary CFG parse counts and bounded actual trees; `examples/scope.json` for truth of two declared two-variable quantifier patterns on a finite relation; `examples/scope-search.json` for a distinguishing finite relation when one exists in the bounded domain. The standard-library helper does not automatically build grammars, resolve coreference or assign real language meaning. No epsilon/unary rules, general probabilistic parsing, natural-language entailment, or translation engine. Human judgment and context remain essential.

Use Human Writing Craft for ordinary audience-aware revision, Literary/Narrative/Aesthetic Reasoning for expressive and narrative effects, Historical Contextual Interpretation for situated semantic change, Semantic Transformation Integrity for source-to-target meaning verification, and Normative Institutional Reasoning for actual rules/permissions. Return readings with concrete structural or contextual discriminators, a clarified expression if requested, and the limits of the evidence.
