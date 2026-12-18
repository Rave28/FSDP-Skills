# Legitimate-demand reference coverage and conditional admission

Development example from WLD-001 and WLD-002, 24 November 2026. This reference is optional for a balance-based leakage inference with independent or derived legitimate-use observations. It is not a field calibration, general sensor specification, deployment approval, or a compulsory workflow.

## One additional distinction: missing consumption is not measurement noise

For a synchronized measurement window, let U = D + L be total external withdrawal, D legitimate consumption and L physical leakage. If a meter records only a covered component D_c and misses legitimate consumption m = D - D_c >= 0, the residual is

    U_hat - D_hat_c = L + m + e_U - e_D.

A correct decoder for the narrower model m = 0 may issue a conditional positive result even when L = 0. If m is unconstrained except for nonnegativity, a positive residual alone does not identify L. When a justified bound 0 <= m <= M and |e_U - e_D| <= E applies, the exact scalar compatible loss interval under the unrestricted nonnegative box model is [max(0,r-M-E), r+E], provided r+E >= 0. Preserve any additional demand/storage constraints when they exist. A joint physical admissible set can be narrower; do not claim interval exactness for arbitrary coupled dynamics.

Inspect measurement routing coverage separately from calibration precision: missed outlets, unmetered legitimate branches, bypasses, missed pulses, delayed availability, shared calibration or aggregation omissions. A consistent set of biased meters can remain blind to the same consumption. Do not substitute agreement between derived totals for independent coverage evidence.

## Shared errors and matched measurement opportunities

When total legitimate use is computed from the same two local readings, Dhat_T = Dhat_A + Dhat_B, retain the exact corresponding error relation e_T = e_A + e_B (and shared omitted-consumption terms). Do not treat the derived total as an independent instrument or assign it a tighter error bound unless a separate physical contract supports that bound. Compare architectures over actual common physical instruments, calibration and timing; additional independently justified information is a changed measurement opportunity, not an algorithmic advantage.

## Separate inference from field admission

Use a nonempty set of compatible worlds. An empty set means inconsistency of the declared model/data/assumptions, not proof of leakage. A nonempty set excluding zero yields conditional positive evidence under the declared model. If zero remains possible, the presence target is unresolved; it is not proof of no leak. Separately record whether the measurement coverage, calibration, regime and availability premises are physically admitted by suitable evidence. A positive mathematical certificate can coexist with UNADMITTED premises. Do not translate it into an operational alarm without the applicable field evidence and authority. A domain field-admission contract remains owned by simulation-to-field-admission when separately requested.

## Exposed development checks (not protected tests)

- In the WLD-002 sector-slice fixture, choose true withdrawals A=1.0 mL, B=0.2 mL, no leak, recorded legitimate use A=0.5 mL, B=0.2 mL, and T=0.7 mL. Hydraulic balances are exact. All five conditional decoder configurations give a positive lower loss bound if they wrongly assume complete coverage within their small stated measurement error bounds. This is an out-of-contract challenge, not a refutation of the conditional decoder theorem. Reproduce using the original `sector_slice.py` in `WLD_002_SUPPLEMENT_ADMISSION_20261124.zip`; use the `decode` function with view {'a':1.0,'b':0.2,'A':0.5,'B':0.2,'T':0.7}. Actual additional checks and input identity are in the associated workspace audit package.
- With sector errors r_A = L_A+b_A-c and r_B = L_B+b_B+c, preserve the one common cut-flow error c. In the sum it cancels, even where separate sector bounds are ambiguous. This does not establish localization or meter coverage.
- With actual complete reference coverage and calibrated errors, retain the original narrower mathematical result. Do not force additional sensors or this challenge into every theoretical calculation.

Source lineage: WLD_001_INTEGRATED_BASELINE_20261124.zip; WLD_CROSS_ACCOUNT_J_WATER_SUPPLEMENT_20261124_EN.zip; WLD_002_SUPPLEMENT_ADMISSION_20261124.zip, `sector_slice.py` and `RESEARCH_NOTE.md`. These records are synthetic/model evidence, not new field measurements. Historical C030 remains open unless actual field evidence changes it.
