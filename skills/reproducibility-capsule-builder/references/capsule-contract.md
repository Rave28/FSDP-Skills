# Minimal reproducibility capsule contract

Use a compact text recipe for conversational handoffs and create files only when requested. For an actual file capsule, a useful default directory is:

```
capsule/
  README.md                 # Exact claim, scope, status and boundaries
  SOURCE_MANIFEST.csv       # Sources, versions, hashes and availability
  RUN_CARD.md               # Executable or non-executable steps clearly labeled
  CHECKS_AND_LIMITS.md      # Expected outputs, tolerances, nondeterminism and gaps
  originals/                # Only original files permitted to be copied
```

No required software dependency or specific directory structure is universal; adapt to the target. Each source-register row records:

`source_id | role | locator | inspected? | original_bytes_available? | version_or_vintage | digest_or_not_computed | access_and_license | required_for_step | unresolved`.

Each run-card step records:

`step_id | prerequisite_sources | exact_command_or_procedure_if_known | environment | parameters_and_units | permission | expected_observable | actual_run_state`.

## Evidence/status distinction

| Status | Meaning | Must not claim |
|---|---|---|
| `REEXECUTED_IN_SCOPE` | Actual stated steps were run and results observed in the current authorized context | Independent physical replication or universal proof |
| `REPRODUCTION_READY_UNRUN` | Materials and recipe are plausibly sufficient, execution not observed | That the result was repeated |
| `PARTIAL_MISSING_DEPENDENCIES` | Known missing originals, packages, credentials, calibration, etc. | A fully executable capsule |
| `HISTORICAL_REPORT_ONLY` | Only summaries/receipts or copied log descriptions available | Present access to raw originals or executed code |
| `BLOCKED_PROTECTED_OR_PRIVATE` | Private/protected material cannot be transferred or used | That restricted assets are included or usable |

## Variants to load only when relevant

- **Deterministic computation:** Pin source revision, input bytes, interpreter, exact algorithm, command, expected hash or mathematical invariant. Avoid mistaking a passing unit test for a proof of all inputs.
- **Stochastic computation:** Record seeds, random source, hardware/runtime nondeterminism, repeated-run requirements and tolerance distribution; one seed is not a general claim.
- **Historical/as-of dataset:** Pin observation definition, original publication clock, specific source vintage, raw value, and admissibility boundary. A later retrospective file cannot silently replace data available at the original decision time.
- **Physical experiment:** Record instrument geometry, calibration, environmental conditions, treatment timing, ethics/safety approvals if required, physical feasibility, sample inclusion/exclusion and noise model. Simulation recipe is not a real-world replication.
- **Protected evaluator:** Preserve only approved public input/schema and the permitted summary; never include private test labels, keys, hidden checkers, leaked benchmark answers or other protected data.

## Small historical example

Reported: "The checker passed 47/47 tests." Available: a dated handoff note only. Missing: checker code version, fixtures, execution environment and raw output. Appropriate capsule status is `HISTORICAL_REPORT_ONLY`; follow-up is to obtain the original permitted artifacts, not to invent command syntax or certify an algorithm.
