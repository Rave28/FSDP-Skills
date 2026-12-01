# Conditional mechanism-discrimination evidence check — FSDP Creativity First v1.3

**Status:** `PROCESS_REUSE_LOCAL / PROMISING_EXPERIMENTAL / CAUSAL_UPLIFT_UNTESTED`; built from FSDP 011–024 archived method failures and FSDP 020 public real-data explorations reported through 2026-11-10. The latest generated 2026-11-10 raw ZIP bytes were not available in the handoff-builder environment, so treat their numerical values as `CONVERSATION_REPORTED` until reattached and checked.

## Trigger and operation (not a mandatory checklist)

Only when there is a consequential unresolved choice between competing scientific mechanisms:

1. **State rivals and the outcome decision.** Generate the strongest available alternatives freely; neither the strong direct baseline nor user should be restricted to a supplied menu. Include possibility that both mechanisms are wrong.
2. **Precompute a discriminating signature.** Predict something each rival implies under an admissible experiment/observation, with assumptions and nuisance uncertainty. If their predicted ranges overlap entirely, do not claim identifiability.
3. **Look for an existing falsifier FIRST.** Search accessible primary evidence to see if the discriminating observation or intervention has already been recorded. If so, do not invent a duplicate experiment. Use direct measurement results before recommending new sensors or data.
4. **Verify actual channel/estimand identity.** Are the observations different measured entities, or copies, zeros assigned by code, imputed proxies, common-denominator transformations, missing/not-detected values, or differently defined analyte `totals`? Source data and assay methods outrank column labels. A second channel is independent **only if its provenance and measurement meaning support that claim**.
5. **If truly missing, calculate minimal evidence.** Prefer a quantitative necessary measurement bound or a lawful experiment with mutually distinguishing predictions before building elaborate models. Log uncertainty and a cheap counterexample. If direct already justified the result, classify `DIRECT_NONTRIGGER`.

## Two FSDP 020 motivating examples, boundaries

- `PKdata::xanthohumol_conc`: an available downstream package object reported metabolite values copied from the parent for medium/high dose and assigned zero at low dose. Source code vs original thesis reconciles this as a **derived data-lineage issue**, not proof that laboratory metabolite values were identical. **Never use this downstream object as independent two-analyte evidence.**
- A 2026 human xanthohumol formulation crossover already compared native/micellar exposure and measured several species. The reported total XN and total IX have different constituent coverage, and a missing-species algebraic bound can be derived under a deliberately narrow common-scaling assumption. A separate existing reported XN sulfate/glucuronide contrast supplies an adverse point-estimate check *without* adding an assay. This is not an identified biological mechanism, a valid human trial recommendation or GPT model uplift.

## False positives and negative transfer

- Do NOT force mechanistic discrimination in a pure theorem, coding task, or already-identified direct solution.
- Do NOT interpret column count as independent measurements; AUC/peak ratios as a molar conversion fraction; a poor curve fit as a unique causal mechanism; or source-authored model error as GPT behavior.
- When source material is unavailable, classify `SOURCE_UNAVAILABLE`, retain ambiguity, and transfer to a new family rather than manufacture data.
- In FSDP qualification an unrestricted A* may use these exact operations. Treatment earns no advantage merely for reciting them; measure task outcomes across fresh, isolated arms, direct-success and no-gain controls, and adverse cases.

## Status-preserving output

`RIVALS | OBSERVABLE_SIGNATURE | SOURCE_OR_MEASUREMENT | EVIDENCE_COVERAGE | STRONG_DIRECT_RESULT | CONSEQUENCE | COUNTEREXAMPLE | SCIENTIFIC_VALIDITY | MODEL_BEHAVIOR_TESTED | ONE_NEXT_EXACT_STEP`.
