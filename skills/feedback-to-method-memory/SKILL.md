---
name: feedback-to-method-memory
description: 'Plain language: learn a reusable lesson from my correction or feedback so you apply it correctly in future similar tasks. Convert an attributable user correction or useful observed outcome into a reusable, optional task-operation cue with its trigger, evidence, consequence, failure boundary and responsible Skill or project. Use when the user explicitly asks the agent or Skill portfolio to learn a generalizable method from feedback or repeated experience, or to recover and adapt previously recorded operational lessons to a consequential recurring task. Produce an operation passport or a scoped reuse decision and a proposed destination. Also review optional competing memory cues, applicable exceptions and adverse evidence against the independently established current task, not automatic memory or Skill edits. Do not trigger for a one-off wording edit, general project history, Skill trace scoring, an unrequested persistent save, or a speculative claim that a method improved model performance.'
---

# Feedback to Method Memory - v1.4-local assessed-attempt and evidence-bound reuse

## Distinct transformation

Convert **supported feedback about an operation** into a *portable, conditional cue*. Capture the actionable mechanism, not just the corrected final wording or a story of success. It is acceptable to retain a useful cue on limited owner feedback without declaring general effectiveness.

## Input and evidence

Use the task context, exact correction or result, actor/source/date where available, previous action, changed action, observed or reported consequence, possible countercases, and intended owner. Distinguish directly inspected events from `OWNER_REPORTED`, `SOURCE_REPORTED`, `INFERRED` and `NOT_OBSERVED`. Never search other projects or persist private text merely because feedback is interesting.

## Procedure

When feedback depends on changed assessment conditions or incomplete records, preserve the original attempt and its assessment binding. Separate answer correctness, rubric compliance, observed reasoning and attributed cause. If several attempts share constraints, retain conclusions that hold across jointly compatible histories even when individual judgments are unresolved. See [joint-history feedback learning](references/joint-history-feedback-learning.md) for the conditional operation; keep the original [assessed-attempt guidance](references/conditional-cue-reuse-gdci.md). Do not require reconstruction when the feedback is already valid and direct.

1. **Identify the operative difference.** Name a recognizable trigger condition and the one changed reasoning/writing/tool operation. If there is no distinct behavior to transfer, respond to the user directly; do not invent a general rule.
2. **Distinguish rule from optional cue.** Preserve an explicit applicable owner requirement as a scoped instruction with its authority and revision; do not demote it to a mere empirical suggestion. Treat a generalization from experience as a candidate cue, not a global command. Separate what the user actually corrected from the agent's explanation.
3. **Bound the evidence.** State which task and result support the cue. A single preference can justify an optional local style choice; it does not establish universal quality or a causal model benefit.
4. **Identify portability and failure.** Explain what should remain invariant in another setting, which domain-specific details must be stripped, and one credible negative-transfer case. Keep useful successful and failed operations with their actual scope.
5. **Find one canonical owner.** Prefer an existing specialist's optional reference or a project overlay. `cross-project-failure-miner` owns repeated incident mechanisms; `skillcoach` owns observed Skill-process scoring; `fsdp-skill-evaluation` owns model method-effect comparisons; `skill-library-governor` owns portfolio changes.
6. **Make the cue retrievable and usable.** Give it a stable operation ID, recognizable trigger, scope, source identity, active applicability conditions, exception and re-entry/revision condition. When a later task expressly needs prior feedback, use available context retrieval to locate applicable cues by actual operation and constraint, not topic alone. Resolve conflicts against current task and owner direction. Apply only the useful operation; do not quote the full history or require a new evaluation for ordinary reuse. See [conditional cue reuse](references/conditional-cue-reuse-gdci.md).
7. **Issue a proposal, not a hidden mutation.** Use `KEEP_REFERENCE`, `PROPOSE_NARROW_EDIT`, `REVISIT_WITH_EVIDENCE` or `NO_GENERALIZATION`. No silent Skill writes, Memory settings changes, external storage, background monitoring or default-on inferred cues. A requested local portable index is not proof of cross-session persistence; keep proposed, actually written and later retrieved records separate. Named edits, if later authorized, go through `skill-creator` and post-change verification.

## Output contract

Provide one *operation passport*: `feedback_source_and_time`, `task_condition`, `old_operation`, `changed_operation`, `observed_consequence_and_evidence`, `validity_conditions`, `failure_case`, `owner`, `proposal`, `persistence_status`. Favor one useful sentence as the cue over an elaborate new workflow. For durable reuse add `operation_id`, `scope`, `authority_kind`, `revision`, `applicability`, and `revisit_when` only if useful. See [passport and transfer contrasts](references/passport-and-transfer.md) when this boundary is ambiguous.

## Negative transfer

A user's objection to stiff Arabic verse can improve a specific genre revision; it cannot prove that the same sentence-length or diction rules improve legal drafting, research articles and dialogue. Preserve original voice and user feedback without inventing satisfaction scores. Protected project mechanisms and secrets must not enter a cross-project passport.

## Optional v1.3: condition-first reuse, not memory voting

When several historical cues might change a consequential operation, bind current scope, admissible moves and decision-changing facts before inspecting favored recommendations. Preserve applicable negative evidence, unknown exceptions and distinct rival moves. Do not rank by repeated retellings or number of favorable examples, or treat an optional cue as authority. Keep a direct adequate alternative when available. Read [conditional cue selection](references/conditional-cue-selection.md) and optionally run `python -B scripts/cue_selection.py examples/cue-context.json examples/cues.json --context-sha256 PIN`. This helper checks explicit exact predicates and source-unit identities, returning optional candidates, conflicts or targeted recovery; it does not infer facts, choose a method, modify memory or establish causal uplift. Use existing Context Engineering and Long-Horizon Executor for the live context and actual work. Do not impose this on straightforward corrections or simple direct tasks.

## Evidence-bound optional portfolio

Local additive enrichment candidate FSDP V1.4a, 2026-11-30; the original base heading and trigger remain unchanged.

When the source revision or availability of a material positive or adverse observation could change reuse, bind the live context and verify the independently admitted local references before selecting cues. Preserve complementary operations, direct alternatives and unknown counterevidence; do not count repeated descriptions as independent successes. Use [evidence-bound portfolio](references/evidence-bound-portfolio.md) and the optional `scripts/evidence_bound_cues.py` wrapper around unchanged cue selection. No mandatory retrieval, automatic execution, memory change or model-benefit claim.
