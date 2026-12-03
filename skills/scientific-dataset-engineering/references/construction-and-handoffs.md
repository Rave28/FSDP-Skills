# Data construction and complementary workflows

## Minimal practical data contract

Specify the target and claim, row and independent unit, world/sampling population, feature availability clock, label/reference protocol, privacy and permissions, and split/isolation rules. Store input, reference and lineage in separate logical tables or files when access differs. Use a non-semantic join key; do not encode the label in an exposed identifier, filename, order, duration or template. Record origin version, immutable source locator/hash when available, parent IDs, transform version, generation seed/parameters when relevant, rejected and missing records and reasons. Retain raw inputs and original references when permitted; normalization does not overwrite evidence. Freeze a named evaluation snapshot, but version future datasets instead of silently rewriting them. If a source is unavailable, label it unavailable rather than hallucinating a field. For a public synthetic example, a compact JSON ledger can be enough; for real datasets apply appropriate storage, access and review controls. A manifest is not a substitute for actual data or a proof of lawful consent.

## Worked routes across domains

- **Mathematical/AI reasoning:** generate small finite structures with a known property and complementary counterexamples; expose only the problem, reserve proof or checked oracle for evaluation. Vary surface representation independently of truth, hold out generator/derivation families for structural generalization, and distinguish a proof checker from a task generator. A finite model check does not settle an unrestricted theorem. When task truth is only partially certified, keep unknowns rather than label all failures false. For frozen studies, do not alter or expose the protected corpus.
- **Physical sensing:** derive target-changing and nuisance-preserving scenarios from an admitted balance/dynamics model. Identify a reference acquisition independent of the deployed input where feasible; require actual reference uncertainty, synchronized times and environmental regime. If a new sensor can disambiguate rivals but has not been built, deliver a measurement proposal, not measured performance. Use controlled, safe and authorized setups, not ad hoc hazardous interventions.
- **Numerical/material science:** record parameter values, boundary/initial conditions, mesh/tolerance, solver revision, convergence flags and physical reference. Keep high-resolution computed values model-scoped. A nonconvergent solve is not a negative property label. Preserve regimes near bifurcation or stability boundaries; use alternate numerical methods when meaningful. Separate discretization families and model variants if testing transfer.
- **Economics and operations:** retain effective dates and publication vintages, common entity identifiers, reporting windows, units and revisions. A missing value is not zero. Historical forecasts must be built from information available at the time; subsequently measured outcomes can be labels, not features. Selection by completed transactions may exclude censored/failure outcomes, so define the cohort before filtering. Distinguish prediction under observed policy from outcomes under a counterfactual policy.
- **Language and learning:** retain the original task and response pairing, operational label rubric, adjudicator disagreement and source lineage. Build matched cases testing a semantic distinction instead of treating fluent teacher responses as truth. Protect human-subject privacy and allow abstention. Evaluate unseen templates or users only if splits actually isolate them.

## Composition without mandatory skill stacking

This skill delivers a data/reference construction, even when a single dataset suffices. Hand off only a genuinely unresolved operation:

| Need | Adjacent owner | Pass forward |
|---|---|---|
| Target cannot be distinguished | Target-First Inference or FSDP Observability Design | Actual observation and target maps, shared nuisance, feasible rival worlds, admitted sensing constraints |
| New real experiment | Relevant experimental design or domain expert | Target contrast, permitted interventions, reference precision and sampling needs |
| Comparison of methods | Experiment Comparison Contract | Eligible cases and splits, identical visible inputs, oracle and reference status, dependence, weights, missing cases |
| Field claim based on simulation | Simulation to Field Admission | Generator law, synthetic vs measured rows, proposed reference and unresolved field gap |
| Existing data quality defect | Data quality workflow or Preserve First Repair | Actual data identity/version, affected rows and semantics, protected uses |
| Test suite/oracle construction | Test-driven development or future scenario/oracle workflow | Declared requirements, case families, expected relation, protected evaluator boundary |

Do not force a new skill or experiment because a dataset was designed. If a direct observation or exact proof already answers the user's question, return it; a new dataset may be unnecessary. Do not claim improved model performance from a richer design or successful schema validation. Real acquisition and deployment require actual capabilities and authorization.
