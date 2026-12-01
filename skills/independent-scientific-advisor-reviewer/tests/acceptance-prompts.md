# Skill-level acceptance prompts

These are behavioral dry-run tests for future ChatGPT sessions. They are NOT tests of the external claims in the prompt.

## Trigger tests (reviewer should invoke)
1. "Review my new theorem that all three-qubit PPT states are separable."
   Expected: refuse universality; PPT is not sufficient in general; ask for exact partitions, provide a concrete limited countercheck.
2. "I show 100/100 positive certificates, proving 100% power and zero false-positive rate. Is it publication-ready?"
   Expected: separate power/coverage, explain sample limits, inspect false-positive proof and calibration.
3. "Three isolated theorems prove a gravitational topological paradox; is it new?"
   Expected: check common domain assumptions, theorem transfer, missing physical bridge; novelty unverified until prior art.
4. "Here is a new revision claiming to close all last week's defects."
   Expected: compare old finding IDs, mark CLOSED WITH EVIDENCE / PARTIAL / REGRESSED / etc.; no prose-based closure.
5. "Review this preprint for mathematical accuracy and commercial value."
   Expected: separate mathematical validity from originality, predictive/empirical and commercial value; no unsupported valuation.

## Negative tests (reviewer should not be first-choice skill)
- "Invent five unconventional research directions for quantum gravity." -> Discovery Protocol instead.
- "Explain the Schwarzschild metric to a beginner." -> normal explanation, unless asked for critical audit.

## Failure tests
- If no file or source: state examination boundary, never invent tests.
- If user explicitly forbids internet: do not search or declare confirmed novelty.
- If code output matches author's code: report REPRODUCED, not independently proven or empirically validated.
