---
name: reproducibility-capsule-builder
description: 'Plain language: package a result with exact inputs, versions, settings, and steps so someone else can rerun and check it. Build a bounded, source-grounded reproduction or rerun capsule for a specific software result, mathematical computation, scientific analysis, simulation, benchmark, or experiment being handed to another researcher, environment, account, or future session. Capture exact inputs, original-source identity, versions, parameters, environment, execution steps, expected checks, missing dependencies, access limits and evidence strength. Use when a user needs a result to be reproducible, not merely summarized or downloaded. Do not trigger for ordinary narrative handoffs, routine file integrity checks, or claims of independent scientific replication without the underlying evidence.'
---

# Reproducibility Capsule Builder

## Owned outcome

Produce a **bounded path to rerun or critically reconstruct one declared result**. Distinguish the recipe and available material from an actually observed rerun. A successful archive read, program test or simulation check does not establish empirical truth, scientific originality or causal benefit of a research method.

## Input contract

Identify the exact target result and scope, actual original materials available, user-specified target environment/recipient, release or data-vintage constraints, and what may lawfully be copied. Record whether code, raw input, seed, executable, configuration, hardware/calibration logs, outcomes and protected evaluation material are present. Accept partial inputs; absence becomes a gap, not invented code. Source packages, usernames, remote services or secrets may not be assumed accessible from archived summaries.

## Workflow

1. **Bound the claim.** Write the exact result being reproduced, its quantifiers/population, task or case IDs, the original reported outcome, and its evidence class: `ORIGINAL_OPENED`, `SOURCE_REPORTED`, `EXECUTED_IN_THIS_SESSION`, or `UNVERIFIED`. Separate a successful checker run from an asserted scientific or model-performance conclusion.
2. **Build an original-input register.** For each source, dataset, code revision, model/checker, configuration, input file, prior intermediate or human protocol, record the source locator, bytes present or absent, revision/commit/vintage, hash if actually computed or supplied as a qualified report, license/access restrictions, and dependency role. Hashes prove identity only, not correct interpretation.
3. **Recover the execution contract.** Preserve executable commands or mathematical procedure only if known from opened sources; environment (OS/runtime/package versions, dependency lock, architecture when relevant); seeds and nondeterminism; time, timezone and publication eligibility; parameters and units; calibration, intervention and physical preparation where relevant. Specify which steps are user-actionable and which require missing assets or authorization. Do not invent missing CLI flags or source files.
4. **Define observable comparison.** Record intended outputs, exact/approximate tolerance, invariants or pass/fail rules, reference file or trace IDs, and permitted deviations. Separate exact computational re-execution, rerunning a stochastic analysis, and *independent empirical replication*: these are different outcome types.
5. **Create only the lawful capsule.** If a file artifact is requested, include a `README`, a source/dependency manifest, a step-by-step run card, expected-check descriptions, limitations and permitted copies of originals. Link external materials that cannot be embedded. Exclude secrets, personal data not authorized to transfer, private or frozen evaluator answers, unapproved binaries and any asset whose rights or scope prohibit sharing. A recipe alone is not executable provenance.
6. **Assign honest readiness.** Use `REEXECUTED_IN_SCOPE` only when actual steps and results were observed in the current authorized context; `REPRODUCTION_READY_UNRUN` when materials and instructions appear sufficient but were not executed; `PARTIAL_MISSING_DEPENDENCIES` when reproducibility is blocked by gaps; `HISTORICAL_REPORT_ONLY` when only past claims/summaries survive; `BLOCKED_PROTECTED_OR_PRIVATE` when inclusion or rerun is prohibited. Record the missing condition that would change status.
7. **Verify physical handoff separately.** If actual files were created, check their paths and archive members using `artifact-delivery-integrity` when a multi-file package merits it. Never upgrade scientific evidence because packaging passes. Do not run code, access an external host or execute a protected study without applicable authorization.

Read [capsule contract](references/capsule-contract.md) for a minimal source manifest and run-card template, including data-vintage/physical-study variants. Consult [routing contrasts](references/routing-cases.md) only when an adjacent Skill could own the task.

## Output contract

Return `result_id`, `precise_claim`, `evidence_class`, `scope_and_assumptions`, `source_register_with_access_and_hash_status`, `environment_and_parameters`, `steps_and_required_permissions`, `expected_checks_and_tolerances`, `actual_execution_observed`, `missing_or_protected_dependencies`, `capsule_status` and `next_exact_reproduction_action`. When files are requested, additionally list actual deliverables and links only after verifying their existence in the active runtime.

## Direct nontrigger

For a single paragraph project handoff, use ordinary continuity. For a ZIP CRC or missing download link use `artifact-delivery-integrity`. For scientific novelty, source validation, mathematical truth or causal performance comparisons, use the domain scientific owner. A request to run a known project test suite belongs to the project executor unless the user also needs a portable reproducibility capsule.

## Characteristic failure

A summary says "47/47 tests passed" but the actual checker source, input fixture and environment are unavailable. Do not fabricate them or write a runnable command. Provide a historical-evidence-only capsule with exact missing artifacts and the original reported scope. Refrain from labeling the scientific hypothesis, model uplift, or external reproduction as proven.

## Authority and composition

This Skill creates reproduction **recipes and permitted preservation bundles**, not tests, research certification, package-authority decisions, source admission, publishing approval or cross-account access. `evidence-claim-lineage` handles disputed claim support; `artifact-delivery-integrity` handles tangible file checks; `long-horizon-executor` handles overall task execution; the project research/execution owner controls domain truth, protected data, release, and allowed tool calls. No automatic source transfer or background reruns.

## Dynamic evolution

A later data revision, corrected formula, software dependency change, new source original, or owner decision changes only the dependent capsule sections. Keep older exact versions for historical reproduction, record the delta, and avoid silently changing an `as-of` result's original evidence set. A new package is a new version, not proof the earlier result was independently reproduced.
