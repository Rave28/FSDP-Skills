# Review output and continuity templates

## Concise referee report

**VERDICT:** [precise result, severity, decision; evidence level]

**CLAIM & EVIDENCE:** [exact formula/theorem/physical prediction; assumptions, sources and actual verification]

**WHAT HOLDS:** [correct narrower statements, never omit genuine strengths]

**CRITICAL FINDINGS:** [ranked severity; current evidence and decisive counterexample or derivation]

**PRIOR ART:** [closest primary work + precise novelty boundary or NOVELTY UNVERIFIED]

**VALUE:** [mathematical; explanatory; predictive/empirical; practical/commercial separately]

**REPAIR:** [smallest lawful correction; whether this makes a *different* hypothesis]

**DECISIVE TEST:** [setup, falsifier, controls, observed vs unperformed, effort and artifact needs]

**INVESTMENT:** [PROCEED / TEST FIRST / REVISE / HOLD / STOP with reasons]

## Severity categories
- **FATAL:** direct contradiction or prohibited/undefined claim for asserted assumptions.
- **MAJOR:** missing essential proof, unsupported physical mechanism or invalid inferential method.
- **MODERATE:** correctable normalizations, incomplete generality, flawed comparison, weaker than claimed novelty.
- **MINOR:** exposition, notation, presentation, missing but straightforward detail.

## Longitudinal version status
For each finding use: `CLOSED WITH EVIDENCE`, `PARTIAL`, `UNCHANGED`, `REGRESSED`, `NEW`. Link status changes to exact evidence, not manuscript rhetoric.

## Optional JSON claim-ledger schema
Use this only if the user requests a machine-auditable project record. The script checks **field completeness, not scientific correctness**.

```json
{
  "project": "Example model",
  "version": "v2",
  "claims": [
    {
      "id": "THM-001",
      "proposition": "For all members of class C, inequality X holds.",
      "assumptions": ["finite dimension", "positive matrix"],
      "evidence_label": "UNVERIFIED",
      "evidence": "No direct proof or counterexample run in this review.",
      "source": "draft.tex, Eq. 7",
      "status": "NEW",
      "severity": "MAJOR",
      "closure_test": "Prove under all quantifiers or construct rank-two counterexample.",
      "decision": "TEST FIRST"
    }
  ]
}
```

Run `python scripts/validate_claim_ledger.py report.json` only for formal projects with an actual JSON ledger. A passed schema check does NOT mean claims are verified.
