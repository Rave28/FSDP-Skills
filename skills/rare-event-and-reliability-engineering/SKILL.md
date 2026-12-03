---
name: rare-event-and-reliability-engineering
description: Construct probability bounds, failure observations, rare-event estimators and reliability design alternatives when rare, dependent, clustered or cascading failures change a decision. Use for redundancy, common-cause dependence, fault-tree assumptions, extreme-event simulation, censoring, and condition-dependent maintenance or inspection with shared crew/spares and joint outage consequences. Distinguish model failure probabilities, sampling uncertainty, structural nonidentifiability, nonanticipative repair feasibility and actual field reliability. Not routine arithmetic, generic premortems, operational safety certification, or failure-enabling instructions. Also use for finite deadline hitting-event committors and exact importance-proposal support/variance certificates.
---

# Rare Event & Reliability Engineering — v1.1 candidate (inspection-conditioned maintenance)

Start with the actual failure event and its observation window. Prefer exact conditioning, enumeration or a direct derivation when possible. Choose the following operations only where they contribute to the target.

## Define the event and evidence law

Specify the system success/failure logic, exposure/demand unit, horizon, repair and recovery rules, redundancy, dependencies, persistent environment and observation design. Separate a failure rate, per-demand probability, availability and time-dependent hazard; do not convert without a valid lifetime/exposure model. For dynamic cascades use the actual time and state transition law; a static failure count is not a cascade model. Separate simulated, source-reported, actually observed and censored events. State how detected and missing failures relate to the true event. Preserve shared exposures and denominators; repeated reads of one exposure are not independent trials.

## Find the missing dependence, not just a small marginal

- Build rival admissible joint failure laws or dynamic mechanisms, including common-cause states, correlated load, repair coupling and observation artifacts as relevant. Do not multiply marginal failure probabilities absent a justified joint law. Pairwise independence need not imply joint independence. A count law does not identify a physical cause.
- For a count-symmetric target with n components, let K be failure multiplicity. A uniform random j-panel chosen independently of the frozen state yields q_j=E[choose(K,j)]/choose(n,j) without exchangeability. Derive sharp finite count bounds from normalization, nonnegativity and admitted moments, retaining compatible distributions. For heterogeneous identity-sensitive targets use the joint labelled state/structure; do not collapse to K. See [panel evidence and bounds](references/panel-evidence.md).
- If the event is all n failing, use exact two-moment endpoint bounds or a more general finite linear program. Reject infeasible moments; do not invent independence. Give witness laws at extrema and retain measurement uncertainty jointly. For any r<n, interpolation constructs exchangeable worlds with identical panel laws through order r and different all-failure risk. Do not confuse a larger sample with a deeper observation. An observed (r+1)-panel event can reject a specified zero-support rival without proving a unique cause.
- For simultaneous, nondestructive, stable readouts, consider sequentially inspecting components in a random order until a healthy one is found. This yields the same all-failure indicator as a complete readout, with expected inspection count sum(q_j, j=0..n-1). The state must remain fixed or an appropriate observation model is required. Do not treat destructive testing, changing exposure, missed observations or selected stressed runs as unweighted random field samples. Preserve safe operating conditions.

## Estimate rare risk without losing failure modes

Use exact conditional probabilities or deterministic summation if tractable. Otherwise choose ordinary Monte Carlo, stratified simulation, conditional Monte Carlo, importance sampling or splitting/subset simulation according to the model. Bind the target law and event, proposal and support, likelihood ratios on the full sampled trajectory or state, adaptation, dependence and randomization. In importance sampling use an unconditional mixture density in the weight when sampling from a mixture. A defensive component from the target law guarantees support and bounds weights only when that target component is actually valid and evaluable. Finite variance or a stable estimate does not prove the stochastic model covers all physical mechanisms. See [simulation contracts](references/simulation-contract.md).

Compare against exact or strong analytic methods where available, then against appropriate direct and stratified simulation with matched information and sample opportunities. Report replication, estimates, bias/RMSE where truth known, zero-event runs, weight/mode diagnostics and interval justification separately. A confidence interval is not a hard physical bound. For zero iid Bernoulli failures in N trials, the one-sided (1-alpha) upper bound is 1-alpha^(1/N); do not report zero probability. If no exposure evidence or distribution is available, return conditional bounds or rival worlds, not fabricated event frequencies.

## Move from result to useful reliability evidence

Locate which failure mechanisms dominate or remain observationally invisible. Design a discriminatory precursor or coverage-preserving test under explicitly admitted conditions. When changing redundancy, isolation, inspection or maintenance, evaluate new joint failure mechanisms, common resources, possible altered exposure and repair coupling. Preserve the original target and actual constraints. Do not promise field risk reduction from a synthetic probability model or infer causality from a dependence signature. Use safe, authorized experiments only; do not provide failure-enabling operational details or certify field safety.

Deliver event and exposure definition; stochastic/structural assumptions; exact/outer/estimated risk result; compatible witnesses or unresolved modes; sampling versus model uncertainty; comparison with the best applicable baseline; and the smallest useful observation or design change. Avoid forcing a simulation if a proof or direct calculation answers the question.

## Optional helper and adjacent ownership

Run `python scripts/panel_bounds.py examples/two-moment.json` or use `examples/matched-panel.json` for exact rational calculations (Python standard library, n=2..128). Input contract and limitations are in [panel evidence](references/panel-evidence.md). The tool checks a supplied count-moment model, not actual failure probabilities, uncertainty coverage, field safety or the completeness of failure mechanisms.

Target-First Inference owns generic compatible-world inference; Uncertainty Calibration owns general statistical coverage; Scenario & Oracle Engineering owns test/oracle construction; Reverse Scenario Discovery owns admissible backward histories; Robust Intervention Designer owns policy synthesis; Scientific Experiment Architect owns experimental preparations; simulation-to-field-admission owns empirical qualification. Invoke only for separate necessary operations. This Skill owns rare/dependent-failure probability reasoning, observation depth, and support-aware rare-event estimation. No compulsory tool chain, no new model-performance claim. See [research anchors](references/sources.md).

## Inspection-conditioned maintenance with shared resources

When repair decisions depend on condition reports, model potential failures under no repair, the joint distribution, the report law, the repair effect and available crew/spares. Use one decision for each actually distinguishable report, with inspection and repair consuming the same budget when applicable. A perfectly informative inspection may be worse than no inspection if it eliminates the repair opportunity. Keep expected penalties separate from pathwise failure caps. For operational consequences shared by several assets, use a joint residual-outage loss table instead of double-counting independent losses; derive it from a compatible downstream model with justified information timing.

Run `python -B scripts/maintenance.py examples/inspection-crew.json` or `examples/production-coupled.json` for an exact one-window finite model with perfect selected repair, joint potential failures, declared report distributions and shared resources. Read [maintenance contract](references/maintenance-contract.md). This operation constructs the best offered inspection and report-conditioned repair subset, including no inspection, or a scoped menu infeasibility. It is not a long-horizon degradation model, a diagnostic claim about an actual asset, a safety certificate or repair authorization. Use an explicit state-transition/belief model for repeated interventions; use Model Composition for coupled downstream losses and Scientific Experiment Architect for a distinct measurement-design problem.

## Optional finite Markov-additive likelihood transform

Local additive enrichment candidate FSDP V1.4a, 2026-11-30; the original base heading and trigger remain unchanged.

For a finite additive Markov reward, if a positive eigenpair of the tilted kernel is available, construct the stochastic transform and full path likelihood; preserve the terminal eigenfunction factor and bounded stopping semantics. Read [Markov-additive measure change](references/markov-additive-measure-change.md) and optionally run `scripts/markov_tilt.py` for small rational given-eigenpair models. Do not infer general tail rates, field reliability, variance optimality or unbounded stopping from this check. Use direct exact methods when adequate.

## Finite hitting-event importance proposals (v1.5-local)

For a finite Markov first-hit event by a deadline, construct the backward committor and exact conditional path law when it clarifies an estimator or a support obstruction. Read [hitting-event importance proposals](references/hitting-importance.md); run `python -B scripts/hitting_importance.py examples/hitting-deadline.json`. Check event support on reachable original paths, return an explicit omitted-event witness before asserting unbiasedness, and compute exact second moment for a complete proposal. Zero-variance conditional sampling is a benchmark requiring the event probability already, not a real-world simulation-efficiency claim. Preserve the earlier eigenpair, panel and maintenance operations.
