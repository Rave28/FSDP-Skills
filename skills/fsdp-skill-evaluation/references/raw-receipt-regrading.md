# Recompute grades from captured outputs (EV03)

Use when a deterministic comparison has an independently fixed criterion and observed local raw outputs. Keep the task result, usefulness of a skill, native admission, and causal method advantage distinct. A valid receipt hash merely binds a record; it does not establish that its declared score follows from its raw output.

## Preserve the causal contract before changing the grader

Freeze case IDs, task-family identity, input identity, opportunity and selection policy, exact arm revisions, expected result or externally fixed rubric, protected per-case constraints, missingness and analysis. Pin the actual evaluator too. Keep candidate generation separate from evaluation. A repeatedly consulted held-out split is development validation; a confirmation family must be independently fresh and unexposed, with actual comparable runs and an appropriate rubric. Do not use bundled examples as fresh confirmation. Distinguish unavailable observations from observed incorrectness; report per-task losses even if an aggregate improves. A protected regression is a review decision under the declared contract, not an invitation to erase a useful secondary operation.

## Concrete failure and repair

The archived EV03 comparison recorded 33/33 correct outputs for each
local reference-selection path. The original contract and rows remain in private
custody. In the bundled synthetic example, both arms correctly return the same
reference set. Change one arm's output to an empty list, recompute its receipt
digest and leave its declared grade at 1. The regrader recomputes 0 from the
fixed expected set and reports an invalid grade. This checks the grader's
behavior in a controlled example.

## Bounded helper

`python -B scripts/regrade_local_pairs.py examples/synthetic-regrade-contract.json examples/synthetic-regrade-rows.json --contract-sha256 $(cat examples/synthetic-regrade-pin.txt)`

The contract contains `schema_version:1`, `regime:LOCAL_DEVELOPMENT`, `arms:{direct:revision_digest,candidate:revision_digest}`, `cases` with `id`, `family`, `input_sha256`, `opportunity`, `grade`, `expected`, `protected`. `EXACT_JSON` compares canonical typed JSON (boolean true is not number 1); `REFERENCE_SET` compares duplicate-free sets of nonblank string IDs. These are intentionally narrow exact graders, not a proxy for subjective scientific creativity. A row contains `case`, `arm`, `input_sha256`, `revision`, `opportunity`, `regime`, `output`, `declared_grade`, `receipt_sha256`. The receipt pin hashes canonical JSON of the row without its receipt field. The independent contract pin hashes canonical JSON of the whole contract. The comparator rejects duplicate rows, incorrect revision or input, opportunity mismatch, digest failure and grade inconsistency. Missing pairs remain missing; a protected loss is reported separately; a nonprotected win/loss tradeoff is not a universal improvement. All results set `native_admission:false` and `causal_claim:false`. No arbitrary evaluator code, protected answers, credentials or external actions are used. This is not a trusted sandbox or authentication system. An untrusted candidate able to modify the evaluator or the independent expected result is outside the contract.

The supplied contract and four rows were constructed for demonstration.
For method comparisons, use a strong direct comparator, matched opportunity,
raw outputs and independently fresh cases. The demonstration supplies no
confirmation or measured model effect.
