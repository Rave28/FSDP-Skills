# From a useful intellectual experiment to a feasible protocol

## Select the depth to fit the work

A mathematical experiment may need only an admissible construction, rival predictions and proof. A computational experiment needs versioned equations, solver/execution boundary, inputs, invariants, numerical checks and reproducible analysis. A laboratory or field protocol needs actual instrument, preparation, calibration, time, experimental unit, permissions and safety. Do not attach a field-validation claim to an exact mathematical result. When the experiment cannot be performed here, give the design and missing prerequisites, not simulated evidence disguised as measurement.

For a substantial protocol, record these elements as prose or a small ledger:

- Claim and outcome: exact target, regime, unit, observable, desired precision/discrimination, and estimand if statistical.
- Rival models and falsification: predicted ranges or distributions per allowed intervention, shared and different nuisances, outcomes that would refute, distinguish, support, or remain unresolved. Include other mechanisms/model discrepancy if material.
- Operations: preparation, controls/blanks, excitation, ordering, carryover/recovery, measurement delivery, branch eligibility and stop conditions, resources and independent experimental units. Identify whether a reset is actual and adequate; repeated readings on one specimen do not create independent specimens.
- Evidence: reference/calibration/uncertainty, raw readings, measurement versus delivery timestamps, assignment and missingness, analysis, exclusions, corrections for multiple decisions, and which procedure is exploratory versus confirmatory. Never tune protected confirmation data.
- Feasibility: physical and practical restrictions, jointly available operations, abort conditions, approvals/consent, safe handling, and unresolved engineering details. Never treat a design artifact as execution authority.
- Outcome interpretation: a mapping from observations to the narrowest supported claim, plus an honest inconclusive/out-of-model branch. Report actual outcomes only if actually observed or computed, with reproducible evidence.

## Illustrative domain transfers

**Hydraulic sensing.** Two models, leak and legitimate demand, can give the same net flow. Consider a lawful controlled isolation or pressure variation that would change one mechanism differently. Do not assume demand stays constant, pressure is known, or pipes are full. Construct a relation retaining storage, timing and demand response; compare joint predictions, then specify independent leak-reference measurement and safe instrumentation. If no isolation or informative pressure control is available, retain the obstruction and design a different observation. Field performance and safety belong to appropriate domain validation. Dataset Engineering owns the observation/reference/lineage records and realistic regime coverage.

**Scientific computing.** Competing hypotheses for a numerical anomaly: a property of the modeled dynamics versus step-size error. Keep model, physical time and initial conditions fixed while refining solver resolution; use an independently motivated invariant/analytic limiting case and, when appropriate, a method with a different numerical failure mode. Refined grids are dependent, not independent replicates. Agreement between methods sharing a defective model does not validate it. A later numerical-discovery Skill may own convergence/regime exploration; here the experiment is designed to discriminate the hypotheses.

**Engineering control.** A hidden actuator response could be insensitive in its current configuration yet distinguishable after a known small excitation or alternate mode. Specify the legal input amplitude, state and rate limits, settling/recovery and measured output. Compare the proposed operation to a no-perturbation baseline and to a simpler diagnostic. Never execute unsafe equipment changes; model guarantees depend on the actual transition and noise constraints.

## Interfaces, not a mandatory chain

Pass a concrete rival/target and observation relation to Observability Design only if the mathematical recovery problem remains. Pass units, branch-specific acquisition events, data partitions, reference definition and hidden target/lineage separation to Scientific Dataset Engineering when the task needs a dataset. Pass competing method comparison and protected confirmation design to Experiment Comparison Contract, but do not confuse a protocol for one scientific experiment with a benchmark of models. For a simulation-to-real claim pass the actual simulation source, assumptions, proposed observations and field rivals to Simulation to Field Admission. Robust Intervention Designer may be needed to synthesize a safety or control policy; this experiment architecture does not grant authorization or certify safe control. Use direct reasoning when another Skill is unnecessary.
