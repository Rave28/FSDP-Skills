---
name: water-network-sensor-research
description: Develop conditional sensing models and prototype measurement designs for intermittent water-distribution networks, early leak detection and hydraulic observability. Use when supply transitions, storage, legitimate demand, leakage, pressure, measurement placement, calibration or timing create competing explanations. Produce target-specific bounds, rival hydraulic worlds and field-evidence requirements; not operational alarm certification, flood forecasting, or generic hidden-state inference.
---

# Water Network Sensor Research — portable core 1.1

## Distinct domain function

Develop a hydraulic sensing question and an informative measurement design for intermittent distribution networks. Distinguish leak presence, location, volume, onset and timely intervention; a bound on total loss need not localize a leak. Do not transfer distribution-leak conclusions to catchment-scale flooding or sewer surcharge.

## Establish the model and competing worlds

Record topology, inlet/outlet flow, sources, storage and pressure boundaries; actual on/off supply and filling regimes; legitimate withdrawals, sensing coverage, synchronization, drift and time horizon. Separate supplied measurements, reported data, simulations and unknowns. Specify the target and decision deadline.

Construct balances and physically admissible rivals, including unmetered legitimate use, storage change, pressure-dependent demand, valve transitions and meter errors where relevant. A residual is not automatically leakage. Keep missing consumption distinct from measurement noise, and derived readings distinct from independent instruments.

Seek informative sensor placement or permitted observations that distinguish the target: paired synchronized flow totals, independent legitimate-use volume, pressure or level traces, acoustic events, or safe bounded interventions when actually authorized. Preserve shared errors and constraints before projecting target bounds. Check nonempty compatibility first; an inconsistent model/data set is not proof of a leak, and a compatible zero-loss world is not proof of no loss.

For a specific two-sector synchronized residual model use [shared-cut balance](references/shared-cut-balance.md) and the exact standard-library helper `python -B scripts/joint_balance.py ...` as described there. It preserves an opposing common meter-error term and bounded missed legitimate use, returns attainable intervals and witnesses, and makes no general hydraulic or field claim. Prefer direct calculation when sufficient.

## Measurement and field boundary

Separate structural identifiability, noisy estimation and operational applicability. Specify the necessary physical assumptions, meter coverage evidence, same-site synchronized records, calibration over the relevant window, independent leak/legitimate-demand ground truth, feasible authorized placement and held-out events. No installation or operational alarm follows from a mathematical or simulated result. Report unresolved premises and the smallest discriminating observation; a narrow conditional answer is useful.

Generic inference belongs to Target-First Inference; generic measurement design to FSDP Observability Design; field promotion of a specified simulation claim to Simulation-to-Field Admission. Use those only for distinct unresolved operations. This Skill owns the hydraulic regime, balance, nuisance and sensor contract. Do not assert empirical detection performance without applicable observations.
