---
name: simulation-to-field-admission
description: 'Plain language: check what real-world field tests and measurements I need before trusting a simulation result outside the lab. Translate a mathematical, numerical, synthetic-data, or laboratory simulation result into a bounded real-measurement and field-evidence contract. Use when the user wants to know what field observations, instruments, calibration, ground truth, controls, disturbance models, sampling plan, or feasibility evidence would be required before claiming real-world predictive, sensing, or operational performance. Distinguish model identifiability from stable noisy estimation and field validity, including revision-bound conditional target decisions from admitted measurement packets. Do not trigger for simulation coding alone, generic experimental brainstorming, unrelated scientific proofs, or field certification/production authorization.'
---

# Simulation to Field Admission v1.1-local

## Owned outcome

Transform a **specific simulation-supported claim** into a source-grounded **measurement-to-claim admission contract**. The output identifies what real observations can distinguish the claim from its strongest plausible field rivals and what evidence would justify exactly which narrower statement. This Skill does not itself run field experiments, confer deployment authorization, certify safety, or convert synthetic agreement into empirical truth.

## Input contract

Accept the simulation's target and claimed performance, model equations or mechanism, original source/version, what data were simulated versus measured, current available field evidence, intended use and environment, constraints, permitted instruments/interventions, and any admissibility or safety rules supplied by a domain owner. If model source, measurement records or instrument specifications are unavailable, mark them `NOT_INSPECTED`; label simulated and source-reported outcomes separately.

## Field admission workflow

1. **Fix the exact claim ladder.** Separate mathematical possibility, simulated output, laboratory/bench result, controlled field observation, generalizable field performance and deployment readiness. Identify the current highest supported rung. Do not translate a high simulation score into a field-performance claim.
2. **Specify a lawful measurement mapping.** For every consequential simulated state/output, name its proposed real observable, sensor or reference standard, physical units, spatial and temporal resolution, sampling window, preprocessing and any quantity that is not directly measurable. Distinguish ideal exact recovery from noisy estimation; state when the proxy itself is not the target. Read [measurement admission contract](references/measurement-contract.md) for complex cases.
3. **Construct strong field rivals.** Add material field nuisance omitted from the simulation: calibration gain/offset, drift, correlated sensor noise, process changes, confounding common causes, missing data, delayed measurements, unobserved operating regimes, site selection and realistic failure modes. Use an admissible rival that reproduces the same observed data but changes the target, if possible. Preserve shared variables and physical constraints; do not assert a rival with impossible preparation or instrument behavior.
4. **Ask if the target is observable at claimed precision.** Determine what parameters or decisions are actually identifiable from proposed observations under the full nuisance model. Where it matters, quantify an error propagation, overlap, uncertainty bound or sampling/selection issue. A unique noiseless inverse need not be stable under perturbations. An infeasible reference measurement cannot serve as field ground truth. Route detailed inverse-problem design to `fsdp-observability-design` when it is a genuinely separate need, not as a mandatory skill stack.
5. **Design the smallest consequential field comparison.** Choose a field protocol with a meaningful baseline/null, calibration procedure, usable ground truth, control conditions, inclusion/exclusion and operating regimes, time-ordering and data leakage protections, uncertainty handling and independent holdout where required. The protocol must be feasible, safe and within the actual user's permission. Specify which observed pattern would favor the model and which would falsify or limit it. Do not require an immediate field trial for a theoretical-only goal.
6. **Bind admission to actual evidence.** Create a row for each field-facing claim recording required source/measurement, observed or merely proposed evidence, measurement limitations, strongest rival, result of any check actually performed, and narrow claim that can currently stand. Do not treat file creation, a simulation replay, model agreement, benchtop calibration or a draft plan as field validation. Preserve positive mathematical findings even if the field inference fails.
7. **Route the next useful action.** Return one discriminating source recovery, calibration, simulation-robustness probe, safe field observation or domain specialist question. If project authorization or safety is unresolved, stop at a read-only design. Do not execute real-world actions, install sensors, claim external approvals or contact a third party without separate permission.

## Output contract

Produce a compact **simulation-to-field bridge ledger** with `claim_id`, `simulated_target_and_units`, `simulation_scope_and_evidence`, `real_observable_and_instrument`, `calibration_and_ground_truth`, `nuisance_and_rival`, `identifiability_and_error`, `field_test_or_control`, `observed_field_evidence`, `supportable_field_claim`, `gap_status`, `next_exact_step`.

Use `SIMULATION_ONLY`, `BENCH_EVIDENCE_ONLY`, `FIELD_EVIDENCE_SCOPED`, `UNIDENTIFIABLE_UNDER_STATED_MODEL`, or `FIELD_LINK_UNRESOLVED`. These are *evidence-scope labels*, not approvals to operate, deploy, certify, treat patients or release products. Load [worked contrast](references/contrast-cases.md) when a simulator has idealized measurement physics.

## Routing and nontriggers

- `fsdp-observability-design` owns narrow mathematical target identification and optimal discriminating measurement design. This Skill owns a **complete simulation-to-real-data evidence contract** across instruments, references, calibration, controls, selection and claim boundaries.
- `independent-scientific-advisor-reviewer` owns full critique of a scientific model, theory, or paper; `reproducibility-capsule-builder` owns rerunning a computation, not field truth.
- `acceptance-evidence-trace` audits externally declared milestones or acceptance requirements; this Skill designs what field evidence would be scientifically needed and assesses its actual presence, not a release checklist.
- Domain-specific safety, environmental or clinical authorities own real experiments, sensor installation, human or animal research, operational changes, and any release decision. Preserve RaSeen same-tree authority, REFLEX vintage/data integrity and FSDP protected experimental conditions when relevant.
- A user asking only to solve a simulator ODE or generate a plot -> use direct domain calculation, not this Skill. A mathematical conjecture without any real-world validation target does not trigger it.

**Characteristic failure:** An ideal simulator uses `y = q` and reports exact recovery. Field readings follow `y = g*q + b + error` with unknown gain and offset. The same `y` can arise from different `q` values, so simulation success alone does not establish field identifiability. Retain the exact result for the ideal model and propose admissible calibration or additional observations; do not claim a field detector exists.

## Optional bound-result claim projection

If a specific threshold claim consumes a finite hard-target result, use [bound-result claim projection](references/bound-result-claim.md) and `python -B scripts/field_claim_gate.py examples/bound-result-claim.json`. Bind the expected target, units, model revision, exact source packet, cutoff, evidence kind and result digest independently of the received result. Preserve strict versus inclusive thresholds, incompatible records, unbounded targets and search limits. A synthetic success remains SIMULATION_ONLY; even a supplied OBSERVED label is FIELD_LINK_UNRESOLVED until the real evidence and field-comparison obligations are qualified. This projection is not the whole evidence ledger, an operational threshold or a deployment gate.
