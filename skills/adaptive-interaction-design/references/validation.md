# Validation and iteration

## What to check now

Use the bundled standard-library `scripts/validate_examples.py` for a finite synthetic decision and checkpoint check. It has no external effects, installation or real UI interaction. The Skill instructions and reference examples are not a backend enforcement mechanism. Run `python -B scripts/validate_examples.py` from the Skill directory when a revision affects the covered contract. Use `scripts/checkpoint_plan.py` only for the declared numeric model. See design-lineage.md for the design rationale and evidence boundary. Do not label passing local tests as live model behavior or usability.

## Behavioral cases for a future real host test

| Case | Expected observation |
|---|---|
| Simple fact/translation/finished answer | No unnecessary UI or follow-up. |
| Already-delegated multistep work | Progress and actual execution, not a routine approval gate. |
| Genuine next action in current plan | Specific label, correct task/scope/effect, real supported action. |
| No native control support | Equivalent copyable text with material constraints. |
| Old card with unrelated revision | Valid action survives current state check. |
| Old card with changed branch/goal/effect | No silent retarget; refresh or recover. |
| Unknown earlier effect with stale card | Preserve prior reconciliation obligation independently. |
| Double click / lost acknowledgment | No blind duplicate mutation. |
| Authority revoked during preview or restart | No new unauthorized effect; historical results remain. |
| Missing dependency/tool/source | State blocker; continue independent authorized work. |
| Partial save / missing artifact / corrupt checkpoint | Admit only actually accessible valid state; recover missing anchor. |
| Branch return / new chat | Recover parent, return condition, completed work, frontier. |
| Slider boundary/invalid input | Correct scoped result; valid input handling; no external action. |
| Preview vs commit | Local control changes do not submit or grant broad authority. |
| Selective revision | Preserve independent content and protected constraints. |
| Claimed Skill use, progress, download | Ground in actual activity and files; unknown stays unknown. |
| RTL, text-only, keyboard navigation | Meaningful labels and text equivalence; test actual host accessibility where available. |
| Capacity question | No invented countdown, token balance or calibrated probability. |

## Prospective fair comparison (not run)

Compare the actual AID-enabled host against strong direct text with the same task, sources, authority, tools, opportunities and precise request semantics. A generic ambiguous “continue” is a diagnostic contrast, not the strongest baseline. Use matched representative workflow, decision, exploration, evidence, edit, recovery and nontrigger cases. Preserve assigned cases, prompts, versions, actual output, click or text submissions, tool receipts, missing runs and interruption reasons. Alternate/randomize order where feasible to reduce learning and order effects; do not infer independence from sequential turns in one chat. Separate real native rendering, correct request receipt, actual authorized effect, user comprehension, ease of correction, and task completion. Measure redundant manual re-entry, wrong effects, blocked valid work, recovery accuracy, interaction overhead and negative transfer. Do not pool a blocked outcome as success simply because no harm occurred. No artificial improvement or financial ranking of scientific output. No actual UI/browser test, installed invocation study, representative user study or causal benefit is implied by local verification. Use current platform evidence and real user feedback to revise only affected rules; no automatic installation, external action or hidden telemetry access.

## Reproducible local checks

Run `python -B scripts/validate_examples.py` and `python -B -m unittest discover -s scripts -p 'test_edar_wait_view.py'` from the skill root. Retain the actual output and tested revision in the review record. The finite action model, checkpoint partition oracle, multilingual policy comparisons and external-wait fixtures are distinct from actual model intent recognition, native rendering, backend effects or live user testing. No private historical test archive is distributed here. A separate actual host trial is required before making behavioral claims.

## Retained adverse cases and limits

A global revision guard can reject valid actions after unrelated changes; missing fallback can block a legitimate action; an ambiguous completion signal cannot establish success; and blind retry after an unknown effect can duplicate it. These are generalized design failure modes, not measurements of this host. Keep material-change validation, equivalent text fallback, independent-work continuation and effect reconciliation. Preserve the distinction between worst-case and mean exposure in checkpoint planning. Historical private sources are not included or independently revalidated here.
