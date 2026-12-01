# Transfer boundaries and FSDP historical negative evidence

## Historical case: graceful-path rank-preserving lift

An archived public FSDP report dated 2026-11-12 (`FSDP_PROJECT_HANDOFF_CONTINUITY_20261123_V2(1).zip` -> `originals/FSDP_GRACEFUL_PATH_LIFT_FIRST_COUNTEREXAMPLE_2026-11-12.zip` -> `REPORT.md`) describes a proposed insertion transformation `I_(j,L)` from a graceful path permutation on `n` labels to a path on `n+1` labels while preserving the old vertex order and label-rank order. The original report states that all 225 candidate parameter pairs failed to produce a graceful extension of a specific 14-vertex witness, and that a smaller seven-vertex witness also had no such rank-preserving insertion. A separate repair-then-extend construction succeeded after relaxing the preservation condition, but did not retain the original obstruction's repair radius.

**Evidence status here: `SOURCE_REPORT_OPENED`, not independently rerun in this Skill build.** Do not use the finite scan to claim impossibility of all possible path extensions or proof of generic monotone radius increase. The reusable operation is: before building an induction on a lifted object, prove the lift exists for every required source instance *and* preserves the property actually used in the induction. A successful construction under relaxed conditions is not automatically a valid lift of the original witness.

## Cross-domain caution: sensing and hidden states

Suppose a toy two-location leak state is `x=(x1,x2)` with `x1,x2 >= 0`, and a single noiseless sensor measures `y=x1+x2`. The two states `(1,0)` and `(0,1)` produce the same reading. An abstract variable representing the total leak can support a correct aggregate-mass statement, but cannot establish **which location** is leaking without more information. There is no witness-independent inverse of this aggregation for the location target.

This is a logical example only. Real water-network leakage includes pressure, time, consumption, calibration and hydraulic constraints. Send measurement design to `fsdp-observability-design` when that is the user's actual target; this Skill only diagnoses a failed semantic bridge in a proposed generative abstraction. Do not claim field sensor accuracy from toy calculations.

## Transfer discipline

When moving an idea between disciplines, transfer the operative relation plus the *exact assumptions* that make its consequence valid. Preserve counterexamples and note changed units, allowable states, physical preparation and legal interventions. No project-specific approval, private implementation, or external result validation moves with an abstract scientific analogy.
