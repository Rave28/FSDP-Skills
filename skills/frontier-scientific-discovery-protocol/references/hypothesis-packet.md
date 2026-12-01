# Discovery output and longitudinal research records

## Optional candidate card (use when a durable record helps)

**ID / working title:** [short informative label]

**Problem:** [the exact unknown it targets]

**Known boundary:** [established facts, models and assumptions]

**New bridge/mechanism:** [new relation, map, transfer prerequisites]

**Minimal formalization:** [state variables, equations/objects, domains, parameters]

**Derivation:** [what follows versus what was postulated]

**Novelty:** [closest theorem/model + difference, or NOVELTY UNVERIFIED]

**Discriminating consequence:** [equation, predicted sign, bound or observable differing from null]

**Consequential challenge:** [counterexample, rival, open proof obligation or unavailable test]

**Next informative action:** [proof, construction, observation or test; relevant controls, required evidence and limits; may be NOT_RUN]

**Level and decision:** [LEVEL 1..4 and PROCEED / TEST FIRST / REVISE / HOLD / STOP]

## Flexible continuity across a research session

Start with a useful question and a direct construction where possible. Expand or reduce the candidate set when useful. Keep valid secondary consequences, theoretical questions and distinct mechanisms; a lack of an immediate empirical discriminator is not a reason to discard an open scientific idea. Record a refutation within its assumptions, salvage the restricted result and choose a new branch when warranted. Use no fixed quota or mandatory selection funnel.

## Legacy evidence-level and decision vocabulary

Keep the historical JSON schema below compatible with the existing validator. Use levels only when a structured portfolio is useful, not as universal promotion gates:

- LEVEL 1: hypothesis or open premise, possibly with a proposed discriminator.
- LEVEL 2: explicit construction with stated checks; not empirical validation.
- LEVEL 3: substantive derived theorem or conditional prediction, with proof/evidence scope and novelty stated separately.
- LEVEL 4: actual additional external evidence (e.g. verified independent proof/reproduction or relevant measurements); specify which claim it supports. No outside review is required for a valid mathematical theorem. Do not treat these labels as a single scalar of scientific merit.

PROCEED, TEST FIRST, REVISE, HOLD and STOP describe a scoped branch action. HOLD on a missing test does not block other science; STOP on a refuted proposition does not close the whole research program. For a schema field that is inapplicable or unverified, say why in a nonempty string (e.g. `NOT_APPLICABLE: theorem is purely mathematical` or `NOT_RUN: no field instrument`). Do not invent a mechanism, bridge or falsifier to fill the schema.

## Machine-readable candidate template
Use only when a durable structured packet is requested; free-form answers need not follow JSON. Validate shape with `scripts/validate_hypothesis_portfolio.py`, whose success does NOT establish correctness or originality.

```json
{
  "problem": "Can a known observable reveal a hidden causal constraint?",
  "version": "v1",
  "candidates": [
    {
      "id": "H-01",
      "title": "Observable-sensitive invariant",
      "mechanism": "Proposed structural relation and why it could exist.",
      "bridge": "Exact source and target domains and tentative map.",
      "assumptions": ["finite-dimensional Hilbert space"],
      "null_model": "Existing model predicting no new effect.",
      "prediction": "Formula or exact observable that differs from the null.",
      "falsifier": "A specified state/experiment contradicts predicted sign.",
      "first_test": "Independent exact two-qubit counterexample search.",
      "novelty": "NOVELTY UNVERIFIED",
      "evidence_level": "LEVEL 1",
      "decision": "TEST FIRST"
    }
  ]
}
```

## Every revision
Track hypothesis IDs and statuses: `CLOSED WITH EVIDENCE`, `PARTIAL`, `UNCHANGED`, `REGRESSED`, `NEW`, or `FALSIFIED`. A revised version is a new hypothesis if a defining assumption or conclusion changes. Record actual source and executed-test provenance; never substitute an AI-generated review for a physical experiment.
