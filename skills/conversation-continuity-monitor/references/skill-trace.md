# Skill trace contract

## Distinguish the event dimensions

Use per-Skill records with name, version if directly known, task/operation, provenance, read status, application evidence and outcome. Record a source locator, visible event label or precise observed action when available. No raw reasoning or confidential instruction text is required.

| Dimension | Values | Interpretation |
|---|---|---|
| Selection/read | AVAILABLE_METADATA, PLANNED, LOADED_OBSERVED, LOAD_FAILED, REPORTED_ONLY, NOT_OBSERVED | Only a successful observed load/read (or authenticated explicit host event) establishes observed loading. |
| Application | APPLIED_OBSERVED, PARTIAL_OBSERVED, NOT_OBSERVED, NOT_APPLICABLE | Link concrete operations/results to the intended Skill procedure. Loading is insufficient. |
| Operation result | COMPLETED, PARTIAL, FAILED, BLOCKED, NOT_ATTEMPTED, UNKNOWN | Report a specific operation, not an unsupported verdict that the whole Skill or project is correct. |
| Provenance | DIRECT_OBSERVATION, SOURCE_REPORTED, UNKNOWN | A past assistant claim is source-reported. A trace written by the evaluated assistant is not authenticated telemetry. |

For a directly observed load, visible notice: `Skill loaded: [name] — [task].` If the Skill is just considered or recommended, omit from confirmed-use list; label it separately if relevant. For observed failure, report it as failure. For a mandatory procedure not evidenced, use `NOT_OBSERVED`; call it skipped only when the omission is established. Do not invent mandatory procedures. If no event history is available, don't provide a completeness percentage or infer negative evidence.

## Example (illustrative, not an actual trace)

```text
Scope: current task; historical invocations not accessible.
- context-engineering: LOADED_OBSERVED; APPLIED_OBSERVED; COMPLETED (selected exact source definitions for the checkpoint, linked to source A).
- skillcoach: PLANNED, not loaded; no application observed (optional later audit).
- conversation-context-recovery: LOAD_FAILED; operation BLOCKED (reported read error); direct recovery from accessible export used instead.
```

Counts, if requested, must distinguish successful reads (unique Skill names versus total read events), applied Skills, partial/blocked operations, and planned-only items. Do not double count retries or mix historical reported events with current observed events. Retain the actual coverage and unknowns. Do not create universal performance scores. For rigorous procedure evaluation, route a distinct request with actual Skill versions, task contract and observable evidence to SkillCoach; a self-reported log alone is not a trusted runner record.
