# Failure feedback and scoped lessons

Use after concrete user feedback, an observed failure or a recurring project's result report. Do not interrupt every request to ask for ratings.

## Capture

Accept free text. Label missing details unknown. Ask for the original artifact or failing requirement only when needed to repair. Persist in an approved project ledger when appropriate; otherwise keep a concise task-local note.

Recommended record:

```json
{
  "run_id": "project-run-id",
  "skill_revision": "BC-2.0",
  "workflow": "IdeaGeneration",
  "effort": "standard",
  "settings": {"candidate_count": 5, "refinement_limit": 1},
  "requirement": "Exact requirement that failed",
  "artifact_ref": "Actual answer/check reference, if available",
  "feedback_source": "user_report",
  "evidence_status": "reported",
  "outcome": "needs_rework",
  "failure_type": "constraint",
  "observation": "What occurred, without a speculative cause",
  "cause_hypothesis": null,
  "repair": "Small scoped change",
  "recheck": {"status": "unrun", "evidence_ref": null},
  "measurements": {"elapsed_s": null, "total_cost": null, "currency": null, "human_rework_min": null},
  "scope": "Applicable task and conditions",
  "counterexample_or_expiry": "When to reconsider"
}
```

This is a recording template, not validated telemetry. Use null for unknown measurements, never zero. Respect collection prohibitions even for anonymous totals/feedback logs.

## Diagnose and repair

Classify constraint/format, correctness, duplicated mechanism, relevance, feasibility, evidence, selection, test design, cost/latency or preference. Separate observation from possible cause; a low score is not a diagnosis.

Prefer the smallest repair preserving valid work. Recheck the changed behavior and all affected constraints. Revise preferences to suit the user without demanding experimental proof. For factual disputes, verify evidence before agreeing or rejecting.

Preserve original and repaired outcomes. A failed field test can reject an idea, implementation or measurement setup; identify which is supported. Reopen rejections only for a concrete repair or new evidence.

## Interpret honestly

- One reported success/failure: task-local feedback, not comparative proof.
- Reproduced artifact-level defect: confirmed failure under those conditions, not a universal causal explanation.
- User preference/acceptance: real evidence of that user's judgement, not market demand or general superiority.
- Matched observations: informative only with documented tasks, versions, settings and confounds.
- Confirmed update advantage: requires the frozen evaluation gate, fresh families and appropriate blind human/domain review.

Use validated lessons as scoped context. Do not silently edit installed skills, protected labels or other project rules. For an explicitly requested skill change use Skill Creator and preserve evidence status. Consolidate repeated lessons rather than accumulating one-off prohibitions; test whether added context earns its cost.

Optional feedback shorthand: “task/run; what failed or worked; usable as-is / needed rework / unusable; correction time if known; relevant artifact.” Accept ordinary conversation equally.
