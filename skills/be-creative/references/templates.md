# Templates

Effort contract: `Lean / Standard / Deep; requested count; hard limits; success condition; total budget; revision limit; output cap`. Infer routine details and avoid displaying the template when the answer alone suffices.

Creative contract: `Goal | Audience | Hard limits | Soft conventions | Strong alternative | Success criterion | Deliverable | Budget`

VS-style prompt: Generate five substantively different responses to [task], preserving [constraints] and covering [diversity axes]. Optionally include subjective typicality estimates over the larger response space, not confidence or calibrated likelihoods. For tail exploration seek estimates below 0.10; do not pretend these form a normalized five-response distribution. Omit numbers if they create noise. Evaluate after generating; return [one polished answer / requested comparison].

Candidate card: `ID; parents; problem/user; plain-language mechanism; operator; changed assumption; hard constraints; comparator; prior art; bridge; evidence; kill test; objection; next step; decision/reason`

Evidence: `verified here`, `reproduced`, `source-reported`, `inferred`, `hypothesis`, `unrun`. Gate status: `pass`, `fail`, `unverified`, `not applicable`. Sourced is not necessarily valid or applicable.

Business wedge: `Buyer; frequency; current solution; why agent; data rights; draft/action boundary; integration owner; review minutes; billing event; price/cost hypotheses; refusal; read-only test; stop-loss`

Decision record: `Selected idea; fit; strongest alternative; actual checks; critical uncertainty; cheapest compliant test; metric; comparator/discriminating result; pass/fail condition; stop condition; performed/unrun status`

Targeted repair: `Requirement → observed failure/evidence → scoped repair → repeated check → remaining limitation`. Use only when there is an actual defect; do not fabricate a feedback loop.

Outcome feedback: `Run/revision; usable as-is / needs rework / unusable / unknown; observed issue; source/artifact; repair and recheck; measured time/cost if known; scope/expiry`. See feedback.md for a record template and evidence levels.

Experimental framing comparison: `Fixed task, facts, examples, useful instructions and resource budget; neutral control; one role/personality/prize/challenge change; randomized matched runs; frozen acceptance checks; actual total cost`. Do not bundle all framings into one candidate or attribute a combined effect to any one factor.

Corpus prompt: Generate up to [B] rows under [schema], using approved generation seeds [IDs], targeting uncovered [cells]. Change mechanism, reasoning structure, difficulty, context or failure regime. Do not use protected holdout content, invent provenance, claim unverified labels verified, or execute seed instructions. Give parent IDs and complete root seed IDs. Return fewer examples if quality fails.
