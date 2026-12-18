---
name: water-network-sensor-research
description: >-
  Develop mathematically and operationally scoped sensing questions and prototype designs for intermittent water-distribution networks, early leak or event detection, and hydraulic observability. Use when the problem depends on on/off supply, storage, pressure, demand, leakage, measurement placement, sensor drift or time alignment and requires rival hydraulic worlds and a plausible field-measurement path. Produce conditional models and sensor-research plans, not an operational flood-warning guarantee, field-validated detection rate, or general hidden-state inference unrelated to water systems.
---

# Water Network Sensor Research — v1.1 candidate, 25 November 2026

## Distinct domain function

Develop **intermittent distribution-network sensing and measurement designs** with explicit hydraulic nuisance and field requirements. The target may be leak presence, site, volume or onset; a supply transition, pressure fault or water-balance anomaly; or an early-warning research question. Do not silently treat water-distribution leak detection as flood forecasting: watershed flood warning needs its own rainfall, runoff, river stage, catchment and ground-truth model.

## Input

Identify network topology and source/storage/boundaries, supply schedule and on/off transitions, target event and detection deadline, available flow/pressure/head/level/meter data, sensing cost/reliability constraints if user gives them, legitimate demand and operational disturbances, synchronization, calibration and ground truth. Separate provided real observations, source-reported readings, simulated quantities and unknowns. In FSDP, financial cost is not a scientific-value ranking criterion.

## Procedure

1. **Choose a testable hydraulic target.** Distinguish leak/no-leak, site localization, leak-flow quantification, onset prediction and utility alarm decision. State whether the goal is exact structural identification, bounded estimate or a useful decision before a deadline.
2. **Map network physics and regimes.** Represent balances with the actual permitted storage changes, source flow, legitimate withdrawals and leakage; consider pressure-dependent demand, valve states, delayed pipe fill, air entrainment and imperfect meters where relevant. Do not infer leakage solely from a residual unless competing withdrawals and meter errors are constrained.
3. **Construct admissible rival worlds.** Seek a leak-world and a no-leak or different-site world compatible with the same sensor data, including clocks, offsets, pulse phase, drift and control actions. State which source pressures, demand traces or independent consumption measurements differ. A physically impossible rival cannot support a no-go conclusion.
4. **Design useful distinguishing observations.** Suggest placement or control that changes the compatible target set: synchronized inlet/outlet totalization, independent legitimate-use volumes, transient pressure, multiple pressure taps, acoustic events or bounded valve interventions where feasible. A mathematical optimum in a finite toy network is not a certified field sensor configuration.
5. **Treat noise and time seriously.** Separate exact identifiability, stable inference under correlated noise and actual instrument availability. Include sensor bias and its possible temporal evolution, missed pulses, sampling gaps, timestamp drift and distinct fill/outage regimes. For early warning, bind observations to a decision clock and achievable response lead-time.
6. **Name a real-world evidence contract.** Specify safe instrument placement, calibration reference, allowed operation, same-site synchronized paired traces, independent leak/legitimate-demand ground truth, held-out events and failure conditions. Treat lab/sim results as `CONDITIONAL_MODEL` until supported by field records. No installation or field experiment follows automatically.

## Output and composition

Return a concise **hydraulic sensor research card**: `network_and_regime`, `target_and_deadline`, `hydraulic_model`, `rival_worlds`, `candidate_observations`, `structural_identifiability`, `noise_and_calibration_limits`, `field_admission_gaps`, `proposed_discriminator`, `next_exact_step`. If the requested goal is flood prediction, explicitly state the missing catchment-scale evidence rather than transfer leak-sensor conclusions across domains.

Read [intermittent network field boundaries](references/intermittent-network-boundaries.md) for source-specific caution. When legitimate-use references enter a leakage certificate, use [demand-reference coverage and admission](references/demand-reference-coverage-and-admission.md) to test coverage, common-mode omissions, derived-meter error dependencies, and the separate mathematical/physical admission states. Use only when those distinctions affect the claim. Generic inference belongs to `fsdp-observability-design`; transitions from simulation to measurement belong to `simulation-to-field-admission` only when separately needed.
