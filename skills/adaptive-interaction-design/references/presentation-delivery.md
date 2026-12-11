# Final presentation delivery and recovery (AID V2.4)

Use this reference when a user reports missing interactivity, when the response would end with an actionable continuation, or when a selected interactive decision/explorer risks being delivered only as instructions. The user wants the actual experience, not a specification of it.

## Separate three obligations

1. **Eligibility:** Is the task at a meaningful response boundary with a real continuation/wait or a materially useful selected interactive decision/explorer? Apply existing nontriggers, protected formats, language and ongoing-work rules. An instruction to execute is not a reason to stop execution for a card.
2. **Realization:** Where the host exposes suitable native primitives, use them in the response itself. Do not output a UI construction recipe, raw implementation syntax, decorative pseudo-button or plain-text card description as a substitute. For a next action, use a functioning control whose request preserves the exact task, scope, protected constraints and intended effect. For an explorer, bind inputs to correct outputs. For a choice, preserve distinct alternatives and do not submit merely on preview. An exact code or prompt deliverable requested by the user remains legitimate content; do not transform it into another task.
3. **Delivery observation:** Check the authored response, not a plan to render it. Actual client rendering and action receipt are separate observations. A successful helper or native-looking descriptor cannot prove either. If the host lacks suitable controls or support cannot be established, offer directly usable text. If the user reports a rendering failure, acknowledge the failure and recover the same action; do not assert hidden telemetry, automatic rerendering or successful execution.

## Response-boundary recovery

| Observed situation | Required response |
|---|---|
| Authorized work still ready | Execute it; do not stop for a card. |
| Eligible continuation, native support, prose instructions only | Author a compact actual interactive action with exact scope. |
| Native control selected but inert or wrong payload | Correct binding before delivery; if unsupported use equivalent text. |
| Wait with known run and attempt | Deliver the actual verify/resume interaction; user completion signal is not success. |
| Host missing support or user requests text | Deliver a usable copyable request, without pretending it is clickable. |
| Client displays the card description rather than the expected control | Revalidate current action, re-present using actual supported native surface, and offer text fallback if needed. Do not reexecute. |
| Client failure makes support uncertain | Supply usable text now; do not claim a native retry rendered. |
| Completed task or protected format | Preserve direct completion/exact format; no added control. |

For en/ar/fr and mixed language, use the actual response language, keeping stable IDs and constraints intact. Keep one useful interaction rather than multiple redundant controls. If a text equivalent is needed, it is the request the user can actually send, not a description of how a future assistant might implement a card.

## Optional regression model and real evidence

`scripts/presentation_delivery.py` is a finite declared-context review function. It compares a selected presentation against a supplied draft descriptor (not a parser of ChatGPT output). It never renders, detects native capability, observes UI, calls a provider, or grants authority. Use `python -B -m unittest discover -s scripts -p 'test_presentation_delivery.py' -v` to check scoped cases and bounded combinations. Ordinary responses need no tool call or mandatory form.

For a live follow-up test, use a genuine active plan with a next step in English, Arabic and French; a real EDAR wait; a protected text-only output; and a finished task. Retain actual visible response and whether a real button or meaningful control appeared, whether the correct scoped request was received if used, and whether no redundant gate was added. For a reported omission, collect the smallest relevant prompt/output pair and any observed host limitation. Distinguish missing activation, wrong presentation selection, authoring omission and client rendering failure; do not assume which occurred. Compare matched eligible outputs before and after the update; report unresolved observations instead of claiming automatic improvement from local checks.

## V2.4 construction evidence (2026-12-10)

On an exact 18-file repository owner baseline, the prior 8 EDAR test methods and all existing finite-model checks passed. After the additive update, 16/16 combined test methods passed, including 11,520 declared delivery combinations; the existing validation program output was byte-identical to baseline. These tests do not observe actual native rendering or automatic Skill activation. No installation, repository update or live cross-session behavior test was performed.
