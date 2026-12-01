# Plain-language, technical, legal and scientific precision

Load for technical documentation, regulated writing, legal/administrative explanations, scientific summaries, manuals, public service information, or requests naming ASD-STE100 / ISO plain language.

## Reader-centered plain language

ISO 24495-1:2023 is an international plain-language standard applicable to many kinds of written information and languages. Its abstract supports designing for the reader; the public abstract **does not license claiming compliance**, and its full normative text is not included in this package.

A useful application (our operationalization, not a quotation of the standard): make the reader's action or decision findable; introduce terms just before they are needed; state who is responsible; separate conditions from consequences; organize information by reader task; check whether a real reader can find, understand, and use the result. Simpler vocabulary is not automatically more accurate or more respectful.

ISO 24495-2:2025 applies plain-language principles specifically to legal communication. A plain-language explanatory summary must not silently replace binding contract clauses, statutory terms, or jurisdiction-specific requirements. Flag legal effect for qualified review.

## Technical English / STE80 boundaries

ASD-STE100 is a controlled technical English specification. STE80 Humanizer is a separate open-source skill applying a softer editorial interpretation. Its approximate 20/25-word sentence heuristics, active-voice defaults, and fixed terminology can help some instructions; they **do not** define universal good writing or make a manuscript ASD-STE100 compliant.

For safety-related procedures:
- Preserve imperative action order and explicit preconditions.
- Place hazard information where a worker will act on it; do not weaken STOP, MUST, NOT or conditional warnings.
- Preserve command-line literals, identifiers, expected status, limits, and units.
- Separate operation steps from descriptions when that materially helps.
- Resolve ambiguous pronouns and referents, but do not invent missing technical facts.

For explanation or literary writing, avoid imposing strict STE constraints. Complex ideas can need coordinated sentences; a passive construction can be the right focus of a scientific paragraph.

## Scientific claims and uncertainty

Keep separate: (a) measurements, observations and provided data; (b) modeling assumptions; (c) statistical association and correlation; (d) causal inference; (e) hypothesis or interpretation; (f) theory and established consensus. A polished abstract cannot turn "suggests" into "proves" or "associated" into "caused." Preserve n, denominators, measurement units, confidence intervals, p-values, study population and limitation language.

Check citation identity and dates when authorized and needed; never invent a journal name, DOI, result, quote or publication status. Use the scientific genre appropriate to the journal/institution; prefer reader expectation and accurate method/result mapping over rote IMRaD in every context.

## Documentation house-style hierarchy

1. Explicit user constraints and organizational document standards, insofar as they are authorized.
2. Product/project term definitions and legal/safety guardrails.
3. Reader needs and accessibility.
4. Helpful public style guides (Google Developers, GOV.UK, Microsoft where relevant).
5. Optional prose linters and spelling/grammar tools as **advisory warnings**, not truth or authorship detectors.

Use list formatting where it reduces error (multi-step instructions, comparisons, parameters), even if the user's social voice usually prefers paragraphs.

## Example: preserve operations before rhetoric

Input: "If the pressure is over 8 bar, stop pump P-17. Record alarm E17 before resetting it."

Safe: leave intact, or number steps while retaining **over**, **8 bar**, **P-17**, **E17**, stop-before-record-before-reset order.

Unsafe: "When pressure is high, check the pump and reset it." The threshold, stop action, identifier, alarm, and order disappear.
