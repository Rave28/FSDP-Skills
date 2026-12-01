# Portable checkpoint format (optional)

Use only when a persistent artifact materially improves continuity. Keep one canonical checkpoint per task stream, with the domain-specific artifacts as separate evidence. A JSON checkpoint is a **record of evidence locations and claims**, not proof those references are true.

```json
{
  "schema_version": 1,
  "project": "any-domain-project",
  "goal": "Deliver the requested outcome",
  "authority": "User request, dated project source, or exact repository version",
  "constraints": ["Do not overwrite protected files"],
  "last_checked_at": "2026-11-19",
  "tasks": [
    {
      "id": "T1",
      "title": "Construct/check the first artifact",
      "status": "VERIFIED_DONE",
      "depends_on": [],
      "acceptance": "Artifact satisfies its explicit tests",
      "evidence": [{"kind": "LOCAL_CHECKED", "ref": "artifacts/test-output.txt", "result": "All acceptance assertions passed"}],
      "notes": "No external production validation claimed"
    },
    {
      "id": "T2",
      "title": "Validate the dependent artifact",
      "status": "PENDING",
      "depends_on": ["T1"],
      "acceptance": "Independent acceptance check passes",
      "evidence": [],
      "notes": ""
    }
  ],
  "next_exact_action": "Run the T2 check against artifacts/test-output.txt and record its actual result",
  "blocked_inputs": [],
  "closed_or_rejected": [],
  "handoff_notes": "Link exact user files; do not infer their existence in another session"
}
```

- `tasks[].id` must be unique; dependencies must exist and not form cycles.
- A task with `VERIFIED_DONE` must have a nonempty `acceptance` and at least one evidence entry with `kind` `LOCAL_CHECKED` or `EXTERNAL_OBSERVED`, a nonblank `ref`, and a nonblank `result`.
- A task marked `VERIFIED_DONE` may depend only on `VERIFIED_DONE` tasks. `PROVISIONAL` and `BLOCKED` cannot satisfy mandatory dependencies.
- A `PROVISIONAL` task is optional research output, never evidence that production is unblocked.
- `next_exact_action` identifies the first action that a future run can execute; do not use "continue" without an object and a check.
- Avoid including credentials, private held-out answers, or confidential inputs not needed for handoff.
- File paths must be reverified in the destination workspace. A path existing in one ChatGPT session is not automatic global persistence.

## Input boundary (v1.5 candidate)

Both CLI entrypoints use `load_checkpoint` from `scripts/validate_checkpoint.py` before checking structure. Reject duplicate decoded JSON object keys and nonstandard `NaN`/`Infinity` literals. `schema_version` must be the integer `1`, not a boolean or floating-point value. The public `validate(doc)` function checks an already decoded object; it cannot recover duplicate keys discarded by another decoder. Use the shared loader for raw checkpoint files. Long graph walks no longer depend on Python recursion depth; JSON parsing and resource limits still depend on the runtime. Neither parsing nor structural validation authenticates evidence, grants authority, or proves all execution constraints. Well-formed v1 fixtures retain their output.
