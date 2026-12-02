# Selective checkpoint migration (v1.2-local)

## Function

Preserve a valid already-played prefix across an authored content revision instead of rejecting every older save merely because the complete release identity changed. A changed future is allowed, but explicitly not certified equivalent. The user chooses whether to use the newly issued checkpoint in that revised story.

## Exact input and applicability

Use only admitted local authored artifacts in the W032 standalone HTML format: one `<script id="bundle" type="application/json">` data block containing `graph`, `media`, `ui`, `embedded`, `revision`, with the W032 `__BUNDLE__` template convention. The input HTML is parsed as data, never executed. Old/new SHA-256 values must identify the artifacts intended by the user or production record, not whichever output is received. Admit both models with their appropriate story/media checks first. The helper checks actual embedded bytes against declared asset hashes, graph binding, computed bundle revision, and identical runtime shell. These are associations, not authenticity or safety checks. Do not use it as a general HTML parser or on untrusted executable material.

The checkpoint is `{"revision": "...", "history": ["choice-id", ...]}`. Validate the original history against its original compiled graph; arbitrary asserted current state is not accepted. Bound inputs to 16 MB per HTML and 20 KB per CLI checkpoint, at most 10,000 choices. Replay both models by the stable choice IDs. Compare scene and variant identity, exact Boolean flags, disclosed facts before/after and reveals, ending, choice order, offered choice-label records for every locale, all current locale entries (including text, alt and audio fallback), referenced asset records and actual hashed embedded bytes, locale order and UI. Internal generated view IDs and representative witness histories need not match. This is conservative: the old format does not record actual locale exposure, so compare every locale and all UI labels, even if only one language was used. Do not infer what a human actually saw, understood or chose.

## Result and use

`PREFIX_PRESERVED` provides the same ordered history with the target revision, matched frame digests, target view and scene, and `future_scope: NOT_CERTIFIED`. Paste only its `checkpoint` object into the new story's normal resume field. Do not bypass the runtime's existing revision check. Keep the original checkpoint and original artifact. The target's unplayed choices and downstream effects can differ; explain the revision before offering the new checkpoint.

`REVIEW_REQUIRED` identifies the first differing frame and changed field categories; no replacement checkpoint is produced. Do not automatically rewind to the last unchanged prefix. Offer the original version, a human-reviewed replay of changed content, or restart, according to the intended experience. Invalid history, mismatched requested artifact, missing or changed assets, invalid bindings or changed runtime shell raise a controlled CLI error. A revision change that preserves semantics but alters bytes may be conservatively rejected; do not claim this is a complete semantic equivalence test.

## Minimal command and example

```
python -B scripts/checkpoint_migration.py old.html new.html save.json --old-sha256 OLD_SHA --new-sha256 NEW_SHA
```

In The Light We Keep, edit the French prose in `window` alone. Histories beginning `read` can be retained, and so can the initial view. Histories beginning `look` require review even if they later converge to the same physical hall. This recovers an otherwise lost function without loosening the original runtime's revision check. No hidden authorization, publishing, real player data, secret storage, or automatic deployment is involved.

When a consumer needs a specific migrated history, define the expected request (old/new artifact digests and checkpoint) before migration. The output `input_sha256` binds that request, not proof of user intent. Reuse Adaptive Frontier Orchestrator's consumer-intent helper only for consequential cross-owner handoffs. Use Cinematic Scene Construction and Localization for actual semantics of edited content and media; a prefix comparator cannot replace their review. Test the actual local runtime where possible.
