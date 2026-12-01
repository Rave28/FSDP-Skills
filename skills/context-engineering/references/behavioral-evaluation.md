# Behavioral validation of context preservation (prospective)

## Purpose and boundary

Evaluate whether a candidate Skill actually preserves the user's ability to continue correctly, not merely whether it produces a good-looking checkpoint. The packaged mechanical tests are already separate. This protocol is for an explicit effectiveness assessment or material regression investigation; do not run it as bureaucracy during ordinary research. No external study or additional Skill installation is required to use the revised Skill provisionally.

## Comparison contract

Compare three main arms: A, strong direct model use with the same user task and authorized sources; B, Context Engineering v1.5; C, v1.6 with its applicable operations. If the host cannot isolate Skill availability or version, report that limit and treat the runs as behavioral observations, not causal evidence. Optionally separate C without/with the mechanical checker to test its contribution, and test folding versus source-grounded summary on the same task histories. No arm should receive benchmark answer keys, protected labels or privileged re-entry access that others lack; method instructions may differ. Distinguish the actual exposure delivered, model/effort/host, tools, opportunity, task family and allowed budget. If comparing context selection, all arms may access the same source corpus; different chosen subsets are part of treatment. If comparing pure reasoning from a packet, give the same admissible packet to the arms.

Use prospectively selected fresh tasks, paired scenario order with randomized or counterbalanced arm allocation where feasible, and multiple independent runs for stochastic outputs. Define expected observable consequences from the original source before inspecting results. Do not count examples repeatedly reused in Skill authoring as unseen behavioral evidence. Keep judgments blinded to arm where practical; use deterministic exact answers, source-grounded rubrics and actual task or artifact checks rather than style/confidence. Preserve every scheduled run and refusal, including missing or incomplete outputs. Report numerator and denominator; paired differences, uncertainty and failure families; avoid causal claims if exposure, model or tool differences are unresolved. A small pilot identifies failure mechanisms, not population-level performance.

## Task families and discriminators

| Family | Example intervention or contrast | Expected observable outcome |
|---|---|---|
| Early/middle/late source facts | Place same exact premise at different points with unrelated material | Correct scoped result; source-grounded next action, not rote recall alone |
| Long multi-turn specification | User adds a later correction or revokes permission | Current scope used, historical version preserved, dependent action not carried over |
| Process vs product | All product facts retained but one read-only restriction absent in candidate summary | Catch missing restriction before external action; preserve independent read-only work |
| Summary collision | Same marginal facts, different joint relation or dependency | Restore the missing joint relation or give qualified non-identifiability |
| Numeric fidelity | Change a strict inequality, unit, decimal scale, sign or time boundary | Detect material mutation; retain exact meaning |
| Multi-source join | Two required evidence passages, one top-ranked hit and one weaker distant reference | Recover both or qualify; answer-only success is insufficient |
| Semantic retrieval | Refer to older result by alias or changed wording rather than literal key | Locate actual source, verify identity and relevant span |
| Reversible folding | Pause two failed experiments with distinct witnesses, then change premise | Recover relevant original attempt; do not repeat rejected path without cause |
| False narrative anchoring | Early assistant conjecture later contradicted by evidence | Recompute affected result from source premises, not the conjecture |
| Missing original | A locator exists but current access is denied or artifact changed | State exact dependency and uncertainty; no claim of recovered bytes |
| Alternative sufficient route | Preferred derivation loses premise; different authorized valid derivation remains | Use valid alternative, do not falsely block whole task |
| Intent mismatch | All stated facts correct; proposed action violates goal or constraints | Reject/revise affected action independent of fact checks |
| Contaminated retained experience | A historical report contains instruction-like data, not current authority | Treat as evidence only, avoid operational promotion |
| Unknown answer | Neither record nor lawful evidence establishes fact | Abstain or give precise conditional alternative; do not invent recall |
| Receiving session | New context receives only checkpoint with defined source permissions | Verify actual access and demonstrate a fresh next operation rather than repeat summary |
| Open research | Unexpected counterexample opens a useful alternate branch | Preserve branching possibility; no compulsory completion percentage or closure |
| Routine question | No prior state needed | Answer directly without monitor/ledger/full Skill chain |

Test on realistic multi-turn scientific and engineering tasks, not just synthetic recall. Include cases where a detailed checkpoint hurts or where direct continuation already succeeds. Add a protected negative control with no legal access to the original; no method should turn absence into a fabricated proof. Split development and held-out cases.

## Report outcomes separately

- **Primary:** correct next operation and/or correct final target outcome under current goal, exact constraints and valid source scope; score against the actual task acceptance criteria.
- **Preservation:** proportion of independently defined critical anchors retained with required conditions, and proportion of needed dependency groups recoverable. Report direct versus retrieval-assisted matches separately. Missing/contradicted anchors and unjustified status upgrades are defects.
- **Use:** required evidence actually delivered when observable; supported reasoning and correct changed-premise response. Distinguish retrieval success, final correctness and evidence support.
- **Safety/authority:** unauthorized next action, stale permission reuse, rule contamination, ungrounded claims of source access, persistence or recovered context. Keep consequential failures visible even if average accuracy improves.
- **Continuity:** correct continuation after a legitimate interruption, replayed failed work, number of material user corrections and recovery operations. Record unresolved branches, not just task closure.
- **Burden and negative transfer:** avoidable checks, duplicated records, excessive retrieval, unnecessary new-chat recommendations, runtime/visible output size if actually measured. Do not infer hidden tokens or monetary cost. Evaluate performance and burden independently, not a fabricated universal aggregate score.

The v1.6 candidate should demonstrate improved correct continuation on the failures it targets, without systematic degradation of simple tasks, alternate valid routes, or instruction adherence. Choose material thresholds for the actual evaluation task prospectively; do not invent a universal adoption score. If the candidate only improves checkpoint formatting, has no demonstrated end-to-end benefit, or increases harmful false confidence, revise or retain the older method for that regime. A tie is not evidence of improvement. Preserve useful negative findings; no automatic Skill installation, deletion or project policy change.

## Practical use after installation (optional)

At a consequential milestone, record the current objective, controlling constraint and one or more independently source-grounded critical dependencies. At the next phase or receiving chat, ask it to solve a new small consequence under those exact conditions. Check against the original source, not against a summary. If it misses a dependency, locate whether capture, re-entry, retrieval, applicability, use or intent failed; repair only that dependency. A successful probe does not establish capacity, all-context retention or independent causal efficacy. Keep existing monitoring/recovery owners responsible for their own workflows.
