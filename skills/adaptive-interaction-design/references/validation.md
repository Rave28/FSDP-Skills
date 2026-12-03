# Validation and iteration

## What to check now

Use the bundled standard-library `scripts/validate_examples.py` for a finite synthetic decision and checkpoint check. It has no external effects, installation or real UI interaction. The Skill instructions and reference examples are not a backend enforcement mechanism. Run `python -B scripts/validate_examples.py` from the Skill directory when a revision affects the covered contract. Use `scripts/checkpoint_plan.py` only for the declared numeric model. See design-lineage.md for the historical source evidence. Do not label passing local tests as live model behavior or usability.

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

## Construction-time verification (2026-12-02; AID_V21_SKILL_CONSTRUCTION)

Executed `python -B scripts/validate_examples.py`: 18 named action fixtures, 6,144 abstract states (32 eligible), 10 routing cases, 7,260 bounded-partition comparisons, 6,372 fixed-count minimax comparisons, 10 invalid-input checks and 4 hazard checks passed. The partition oracle enumerates all contiguous partitions for vectors of lengths 1–5 with entries 0–3; it calculates batch sums independently. The action oracle checks an explicit positive eligibility predicate and preservation of pending and independent axes, not actual state detection or enforcement. The two channels share the semantic model; this is structural parity, not behavioral evidence. The three documented CLI examples ran successfully. The original archive's two numeric result JSONs were reproduced byte-for-byte by running validate.py and matched_checkpoint_comparison.py on a separate extracted copy. The earlier 32 process-exit trials are archived results, not a new process-exit run in this construction. No native UI/browser clicks, real external effect, installation, cross-chat persistence or actual model-comparison trial were exercised. No estimate of current chat capacity was obtained.


## V2.2 language parity repair (2026-12-02)

Incident: the user reported English nonfunction. The archived V2.1 entrypoint already used English instructions and contained an English next-step example. The accessible evidence does not include the exact failing prompt/response or an authenticated selection/load/rendering trace. Static inspection found underspecified routing for terse continuation requests, potentially competing direct-text guidance, and no matched multilingual regression. These weaknesses motivate a candidate correction; they do not prove the unique incident cause.

Changes: explicit multilingual semantic routing, response-end default after executing work and alongside other Skills, clear text-only and protected-format exceptions, and language resolution that preserves identifiers and authority. Retain all 57 interaction patterns, action integrity, continuity and numerical planning capabilities. Add the [language parity reference](language-parity.md), including prospective English/Arabic/French prompts and mixed-language cases.

Local policy tests use supplied semantic contexts, compare presentation choices across locales, and verify that execution admission is separate from presentation. They cannot establish that an installed model recognizes natural-language intent, selects this Skill automatically, or renders a control. Actual matched English/Arabic tests in the user's host are still needed to close the reported incident. No installation or settings change is part of this repair.

Executed local V2.2 checks: original 18 named action cases, 6,144 abstract action states, 10 routing cases, 7,260 bounded partition checks, 6,372 fixed-count partition checks, 10 invalid-input checks and 4 hazard checks all passed. Added 48 named locale-policy cases, 6 response-language selections and 1,024 locale-context comparisons (256 declared contexts x 4 locale labels); all passed. These exercise a finite reference policy with supplied intent, not real natural-language activation or UI behavior. Live tests executed: zero.
