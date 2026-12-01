# FSDP domain-specific discriminators and failure boundaries

This reference reports existing source-identified results as historical evidence; it does not reproduce original datasets, verify worldwide novelty or establish a benefit caused by this Skill.

| Source family | Observation-equivalence challenge | Proposed or established discriminator | Specific boundary |
|---|---|---|---|
| SC-001 finite-rate hidden circulation | Same population trajectory and period transition kernel with different current | Linked phase-resolved current/readout, or establish exact impossibility with given channels | Full-cycle vs phase-specific target; missing unequal-rate source; enforce positive rates and preparation |
| SC-003 molecular-motor sampling | Observation/sampling can reverse an apparent time-asymmetry sign | Calibrated raw trajectory observation model with timing and exposure | Camera averaging ≠ decimation; physical direction has not necessarily reversed |
| SC-004 catalytic kinetics | Four-state process and rival model fit same observations | B-preload/A-only contrast and measured kinetic follow-up | Model admissibility, rate calibration, noise; original source script recovery |
| SC-005 pulsed / two-color photochemistry | Different illumination histories can affect yield even with matched average | Calibrated timing/wavelength response | Pure toy rates cannot prove actual reaction advantage |
| SC-006 triple reporter | Correlated reporter readouts admit hidden-state and shared-background explanations | Optical-background controls or independent calibrated reporter | Correlation ≠ inheritance; common artifacts can match contrast |
| SC-008 WASP-19b | Stellar contamination and planetary signal ambiguities | Full covariance / independent stellar probes | Archived rank result is conditional on independent-error model |
| SC-010 tracer flow | Calibration/nuisance prevents naive circulation identification | Reciprocal tracer contrasts under justified calibration | Unknown gain or missing reciprocal observations break invariance |
| SC-013 diffraction handedness | Two-energy sign and gain ambiguity | Raw multi-wavelength reflection/dose and gain measurements | Raw independent wedge data missing; numerical sign alone not full crystallography |
| SC-019 partition calibration | Whole / subset measurements share a bias | Paired whole-minus-complement contrasts; row-space target criterion | Same-bias-within-pair, actual partition measurements and no unknown gain |
| SC-023 optical dimming | Nuisance PSF and spatial localization | Cumulant or calibration-independent localized contrast | Data availability, actual PSF noise family, identifiability ≠ precision |
| SC-024 quantum measurement settings | Restricted fixed settings miss a desired information class | New observable/POVM or prove lower bound | Source's model constraints and noise must remain stated |
| SC-025 temporal chemical schedules | Matching local-count statistics can hide opposite growth | Preserve ordered schedules or joint transition statistics | Average/finite seed/phase can rank schedules differently |
| SC-026 homometric mechanical structures | Same diffraction may hide different mechanical modes | Mechanical mode/constraint probe, not diffraction fit alone | A harmonic zero mode need not be finite physical mechanism |
| SC-027 restart scope | Repeated attempts leave shared hidden causes intact | Vary true reset/preparation history | Repeated independent draws do not reset the hidden environment |
| SC-029 clock aliasing | Pooled/sampled observations can reverse apparent circulation | Timestamp-aware inference, calibrated jitter and absolute information | Correlated errors and tiny absolute information may defeat inference |

Exact archive-member locations are in `FSDP_CLASSIFIED_PROJECT_COLLECTION_20261115/02_SOURCE_NAVIGATION/FINDING_SOURCE_LOCATORS.csv`. Original reports and scripts remain in the V4+companion archive; they are not packaged into this lightweight Skill. The external source locator is required before upgrading a report to verified experimental evidence.

## Linear additive-bias example

Atomic disjoint group counts `x=(2,3,5)`. Three *actual* paired whole-minus-complement readings yield `d=M x` with rows of `M` equal to `[1,1,0]`, `[0,1,1]`, `[1,0,1]`. Because `[1,1,1]` lies in the row span, `N=(d1+d2+d3)/2=10`. If only the first two measurements exist, `(2,3,5)` and `(3,2,6)` yield identical `d=(5,8)` but totals 10 and 11, so the total is not identifiable from those two differences under the unrestricted model. Noise, bounded counts, mixed biases and missing complement readings require further assumptions.

Use this as a *worked illustration*, not as evidence that ordinary repeated readings of an unknown whole automatically provide those three independent contrasts.

## Reconciliation qualification, 16 November 2026

SC identifiers above belong to the imported package's external source map, not automatically to this account's catalogue. These are reported precedents, not fresh verification. The B unequal-rate report/code is available in the previously classified collection; the earlier missing-source statement was scope-specific. Current target definitions still require checking.
