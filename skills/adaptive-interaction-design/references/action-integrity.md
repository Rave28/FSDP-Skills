# Action integrity, authority and recovery

A card carries intent. It does not create authority or an atomic operation. Apply the same meaning to a precise text request and a native control.

## Action record (proportionate to consequence)

Identify the project/branch/object/task and, where relevant, revision or effect identity; the goal; intended change/output; scope and exclusions; material dependency and contract references. Use only facts known in the current context. Do not invent IDs if a natural unambiguous name suffices. A historical identifier is a locator, not proof of current state. Bind the effect to a genuine receipt or idempotency key only if the actual system supports it; a locally invented string alone cannot prevent repeats.

Before a consequential new effect, check current state and applicable permissions independently of the rendered preview. Verify the material goal/effect, prerequisites, protected constraints and identity. Use selective validation: unrelated metadata, harmless formatting or an unrelated branch update need not invalidate an action. A changed target, scope, governing assumption, authority, dependency or incompatible source revision may invalidate it. If valid, continue within scope; if stale or information is missing, recover the relevant state, refresh or request the missing material decision. Never retarget an old “next step” silently.

## Two separate resolution axes

1. New-effect admission: missing state -> recover; stale identity/contract -> refresh; already completed -> show evidence; unknown previous effect -> no new effect pending reconciliation; revoked/missing authorization -> do not execute; unavailable dependency or tool -> report exact blocker; otherwise eligible, not yet executed.
2. Prior-effect reconciliation: keep every unresolved prior effect visible even if the clicked action is stale, permission changed or new execution is blocked. Read authoritative records only within current read scope. If successful effect is verified, record it without repeating. If definitely absent and authorized, retry as appropriate. If outcome is unknown, prefer an actual supported idempotent retry with current authorization, or preserve the unresolved state. Do not automatically retry on timeout, missing response, lost acknowledgment, a changed key or a user clicking twice.

In both cases continue independently authorized work that does not depend on the unresolved effect. Read-only reconciliation itself may require access permission. A revoked write grant does not erase an already verified historical effect or automatically grant read access. Never expose sensitive receipts in a UI unnecessarily.

The finite reference model in `scripts/validate_examples.py` exercises this admission/reconciliation separation on synthetic data. It is not a production backend, authorization checker or actual UI. Do not use model labels as enforcement.

## Why reconciliation is necessary

After an interruption, two worlds may have the same local record: in one the remote effect occurred, in the other it did not. Retrying can duplicate it; skipping can omit it. No unconditional retry/skip decision can guarantee exactly one effect in both. Authoritative observations or real effect-level idempotency can resolve the problem under their actual contracts. Mere state checking followed by a separately mutable write still has a race; only backend atomicity or comparable real guarantees can close it. Do not claim a local checkpoint establishes remote state.

## Authority and recovery interactions

Use a preview of object, effect, scope and material consequences for genuine external or irreversible actions requiring authorization. Distinguish “choose an option”, “request analysis”, “authorize this exact effect” and “effect confirmed”. Do not treat a choice, copy, slider, card display or ordinary follow-up as broad permission. Enforce the actual higher-priority project and tool rules. Recheck on execution, not merely when rendering. Offer cancellation, correction, undo or restore only if genuinely available; distinguish undoing a local edit from reversing an external consequence. If no supported cancellation exists, do not offer an inert Stop button. Recover or re-preview from current state rather than restarting unrelated work.
