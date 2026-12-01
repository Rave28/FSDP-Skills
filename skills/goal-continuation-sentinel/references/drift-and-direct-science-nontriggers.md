# Drift versus legitimate science: routing examples

These are **illustrative source-grounded design cases**, not observed Skill executions or evaluation outcomes.

## A. Owner changes the active goal after valid research

- History: a scientific inquiry has produced useful results; the owner now explicitly prioritizes developing a bounded collection of Skills.
- Proposed next action: begin another unrelated theorem branch merely because the existing sequence was productive.
- Sentinel trigger: YES, if the assistant's continuation choice genuinely conflicts with the newer goal. `SWITCH` to the next named Skill-development action. Preserve prior theorems and open scientific questions as valuable secondary work; do not call them failures.
- Source origin: GP03 V3 registry and historical L01 of FSDP 001-029. This is a design motivation, not a newly confirmed causal study.

## B. Authorized open scientific continuation

- Owner: "Continue developing this theorem and explore its consequences."
- Assistant has a substantive mathematical next question consistent with the same goal.
- Sentinel trigger: NO. Answer directly or use `recursive-scientific-inquiry` when relevant. Long-horizon science does not need to be interrupted by a mandatory method experiment or goal audit.

## C. Milestone claimed as achieved impact

- Claim: "The package passed lint, therefore the Skill makes the model more creative."
- Distinct owner: `goal-proxy-drift-auditor`, because the dispute concerns the validity of the claimed proxy-to-outcome inference, not whether the *next action* follows the goal. Preserve structural validation without converting it to a cognitive result.

## D. Ordinary multi-step execution

- Owner: "Finish the remaining chapters in order." Each chapter is part of the explicit target; dependencies are clear.
- Sentinel trigger: NO. `long-horizon-executor` handles completion; a sentinel would add overhead with no consequential direction decision.

## E. Conflicting or unavailable goals

- Historical summary suggests aim X; a newer user statement suggests aim Y, but the source is not accessible and they imply incompatible next actions.
- Sentinel action: do not select one as authoritative by filename or timestamp alone. `HOLD` only the affected direction if resolution is necessary; continue independent permitted work where available. Mark `GOAL_UNRESOLVED` and name the minimum evidence or question required.

## Negative transfer to avoid

A sentinel that interrupts every genuine scientific next question with a goal questionnaire suppresses the user's endorsed exploratory aim. A sentinel that forces a frozen model-comparison study because a theorem was proved confuses scientific validity with method benefit. A sentinel that keeps recommending more documentation without a new consequence substitutes its own process for the requested result.
