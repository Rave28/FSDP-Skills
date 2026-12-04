# Report-bound quality predicates

Use only when the intended acceptance condition can disagree with a checker's execution status or incomplete report. If a reviewed existing verifier already enforces the complete current predicate, use it directly. Do not replace its semantics, add an arbitrary metric, or require an extra parser for a cheap reliable direct check.

## Bind the two propositions

1. Independently admit the consumer's actual rule, threshold, unit, target scope, expected coverage and revision. Define what PASS, FAIL and unresolved evidence mean before observing results. Retain required checks and actual approvals.
2. Inspect the actual checker contract and version. Bind the exact executed input and attempt to its received stdout/report and completion status, using the supported adapter. A successful invocation does not necessarily imply zero findings; other tools use nonzero specifically for findings. Follow the actual tool semantics rather than universalizing a particular exit convention.
3. Check schema, report identity, completeness and required coverage; an empty or missing list is not automatically a clean report. Verify the real observation/producer binding independently. Use exact declared coverage where available. A self-asserted digest, attempt or `complete=true` is not evidence that the report is authentic, that the expected universe is complete, or that the scanner detected every violation.
4. Evaluate the actual domain predicate. A valid complete report violating the condition gives FAIL. A complete current admissible report satisfying the condition gives PASS only for that predicate. Failed execution, missing required evidence, contradictory or malformed report, stale revision/attempt and incomplete scope give HOLD when the predicate is not established. Preserve independently supported negative evidence even when other checks are missing. Do not present HOLD as success or a substantive failure unsupported by evidence.
5. Use a known violation, valid clean control and error/incomplete control. Compare with direct evidence interpretation or an adequate domain verifier on the same inputs and rule. Distinguish a synthetic contrast, actual checker output, model behavior and operational quality assurance.

## Executable finite fixture

`examples/quality-report/scanner.py` is a new authored, benign synthetic inventory scanner. It consumes a nonempty bounded JSON list of unique `id` and integer `quantity` records on stdin, reports one row for each ID, and intentionally exits zero on a successful scan even if negative quantities produce HIGH findings. Invalid input produces a nonzero exit. It does not scan a user's actual project or inventory.

`quality_report.assess(exit_code, raw, contract)` in `scripts/quality_report.py` receives the actual process exit code and raw stdout bytes from a trusted local adapter. The separately admitted contract has exactly `scanner`, `rule`, `input_sha256`, `attempt`, `row_ids`, `max_high`. The fixture expects scanner `inventory-fixture-v1`, rule `negative-stock-v1`, a current nonempty attempt label, the input bytes' SHA-256, independently enumerated nonempty unique row IDs and a nonnegative integer threshold. Report schema 1 has those identity fields plus `complete: true` and one `{id,severity}` row per expected ID. Severity is exactly NONE or HIGH. Unknown or duplicate fields, missing/duplicate/extra rows, stale identities, invalid threshold, empty/malformed data or nonzero fixture exit yield HOLD. The threshold is supplied by the consumer, not selected by the checker. It returns PASS iff the complete admitted report's HIGH count is at most the threshold, FAIL otherwise. This bounded parser is not a general scanner adapter or authentication mechanism; a forged complete report with false row contents can still pass, so use only actual captured output of a reviewed checker. Its row universe must be independently complete.

Example: quantities `[4,-1,5]`, rule maximum 0 HIGH. The fixture scanner exits 0 and reports one HIGH; correct acceptance FAIL. `[4,0,5]` with the same rule passes. If the scanner cannot parse input, or its report is incomplete/stale, HOLD. For a permitted maximum of one HIGH, the first complete report passes that distinct predicate; do not silently change a threshold to get a pass.

Run from the skill root:

```
python -B -m unittest discover -s tests -p 'test_quality_report.py' -v
```

The tests launch actual local synthetic scanner processes, compare the acceptance decisions to direct examination of the same input quantities over 27 vectors and 3 thresholds, and exercise malformed, stale and incomplete reports. These are exposed deterministic development cases, not a model trial, real scanner audit, security proof or readiness certification.

Source: HXSK transfer V2 HXSK-C03 and D09. This optional reference fills the report-to-predicate seam without changing the existing finite trace/refinement operations. CI/CD and Automation owns exact candidate CI evidence and actual pipeline semantics; Test-Driven Development owns regression witnesses. Reuse a verified domain gate rather than creating a competing quality contract.
