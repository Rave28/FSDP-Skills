# Workflow, execution horizon and continuity

## Work presentation and navigation

Use the existing plan and live goal, not a new invented roadmap. Show phase, completed/remaining/blocked work, dependencies and actual evidence only when they are known; prefer counts with a stable denominator, or a status instead of fabricated progress. Preserve completed and rejected work. Distinguish proposed, planned, attempted, executed, verified, unresolved, blocked and not run. Show a genuine next step at a natural boundary with the exact scope and output. Apply the same native-card default at the end of a response after execution in every language; continue already-authorized work before presenting the boundary. Resolve short follow-ups from the live branch and prior instructions, not the wording alone. Offer alternatives only if they represent legitimate different work.

Execution-scope options when relevant: this step only; step and its descendants within the stated branch; current phase; continued progress toward the authorized goal. These are request choices, not blanket grants or background guarantees. If autonomy is already clear, do not ask the user to choose it again. Preserve main-goal, parent branch, purpose, return condition and any unresolved independent task when entering a side mission. Use domain planning/execution and goal-continuation owners for ordering and scientific or engineering decisions.

## Frontier checkpoint

When meaningful work might be lost, retain the smallest sufficient current-state record. Reuse the prior valid checkpoint; update material changes. Save or expose a copyable capsule within actual available authorized storage. Include:

- current goal, project/branch and applicable authority/constraints (historical grants separated);
- material decisions, definitions and source/revision locators;
- completed results and evidence, failed paths, pending tasks and dependency frontier;
- attempts and unresolved external effects, missing sources/permissions;
- actual artifact identities and locations with integrity/access evidence when available;
- exact next executable action, independent alternatives and return obligation.

Check that the saved artifact actually exists and the receiving host can access it; a local hash verifies bytes, not truth, authenticity, persistence across sessions or correct interpretation. When unavailable, give a self-contained copyable capsule and name any files that must be transferred. Do not silently upload externally, overwrite, install a Skill, alter settings or schedule work. If a hard limit arrives without warning, an earlier checkpoint may be the only recoverable state. Never claim no data loss beyond the stated durable records.

For re-entry, recover the latest applicable state before executing a dependent action; check exact goal, identity, constraints, source/artifact availability and revision, pending effects, frontier and authority. Do not redo verified tasks simply to reestablish a step counter. Keep unrelated valid work. Use Conversation Continuity Monitor, Context Engineering, Conversation Context Recovery and Long-Horizon Executor only for their needed operations. Use a new-chat handoff when useful; do not imply the UI opens or resumes a different conversation unless the host actually supports it.

## Risk and timing

Capacity and time-to-chat-limit are UNKNOWN absent current reliable platform data. Separate context window, conversation length, output limits, execution timeout, usage allowances and context degradation. Transcript size and elapsed time do not reveal remaining capacity. A warning is a warning, not a countdown. Use the continuity monitor's observed risk assessment when applicable; its approximately five substantive turns is an optional backstop, not a platform limit, universal checkpoint cadence or calibrated prediction. Save at meaningful changes, before costly or irreversible effects, or when possible loss is consequential. Report live warnings and continue independent authorized work where possible.

For a known finite sequence of nonnegative work durations d_i and exposure limit L, split at admissible completion boundaries. Greedily extend each contiguous batch while sum(d_i) <= L, then save. This minimizes the number of batches for the stated model; no extra saving overhead, overlap, uncertain duration or branch dynamics is modeled. If any indivisible step exceeds L, split it into useful recoverable substeps or relax the target. A guarantee of actual time exposed requires justified duration upper bounds and successful durable saves, including relevant save latency if elapsed-time exposure matters. Estimated durations imply conditional estimates only. Mean loss and worst-case loss are different objectives; compare equal save counts where meaningful. A crash during a step or save may lose partial work as well. No universal “every five steps” rule.

Optional local helper (standard library):
`python -B scripts/checkpoint_plan.py plan --durations 2,1,7,2,3,9,1,4,8,2,2,6,1,8,3,2,9,1,5,4 --bound 10 --unit minutes`
`python -B scripts/checkpoint_plan.py plan --durations 2,1,7,2,3,9,1,4,8,2,2,6,1,8,3,2,9,1,5,4 --saves 4 --unit minutes`
Use only on supplied or expressly hypothetical positive/nonnegative integer durations in a common unit. It returns batch boundaries and exposures, not actual saves or actual project time. Fixed save count minimizes maximum exposure only; ties need not minimize mean. The included reference case has 80 minutes, four regular saves max 24, best four saves max 22, ten regular saves max 12, and a bound-10 plan with ten saves. For real branching work use the admitted current frontier and domain dependencies instead of extrapolating a linear plan.

For a hypothetical constant conditional probability p of interruption per step, P(no interruption through n steps)=(1-p)^n; to target q, p<=1-q^(1/n). The chain formula with varying conditional hazards is the product of survival terms, not an assumption of independent observed failures. A branching expectation N0/(1-b) applies only under a subcritical branching model with common expected offspring b<1 and no finite truncation; it is not an estimate of actual project size. Use measured hazards only if the data and model justify them; otherwise label every value hypothetical. Use `python -B scripts/checkpoint_plan.py risk --steps 40 --hazard 0.01 --target 0.95` for a scenario, not a real ChatGPT prediction. For p=1% and n=40, success is about 66.90%; the allowed constant conditional p for 95% is about 0.12815%. Never show a synthetic probability as actual reliability, remaining conversation time or measured account limit.
