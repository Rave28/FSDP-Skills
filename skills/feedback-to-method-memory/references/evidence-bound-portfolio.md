# Evidence-bound operational portfolio (EV01/EV02)

**Trigger:** a useful prior operation depends on an exact result, a source revision, or an adverse observation that may have changed or become unavailable. For an ordinary direct answer, do not build a portfolio. Preserve distinct verified capabilities rather than select one winner from counts of successes. An operation is a conditional transformation, not a topic, a score, an instruction to repeat a successful action, or a new standing authority.

## Learn the condition rather than the action

Use the existing operation passport and `cue_selection.py` semantics. Pin the receiving context independently; represent each positive or negative observation by a unique evidence unit and its own applicability predicates. Preserve alternative methods and unknowns. A quality-diversity view is a derived index: retain a candidate for its distinctive supported consequence, a different useful domain, or a failure boundary. Do not aggregate incomparable objectives into a creativity score. Several descriptions of one witness are not independent evidence. Keep unsupported hypotheses distinct and retrievable, but not as established instructions.

Worked transfer: a serialized library service can safely reuse a verified idempotency key for the same live payload and generation. In V1.4a's exposed model an old generation was atomically retired after verified absence. Retrying it returned `RETIRED_REVISION`; a new revision was needed. The receipt for the new request did not establish collection; service outcome became `COMPLETED_IN_MODEL` only after the separate collection event. The conditional cue is "bind the operation to its live generation and verify the human-goal completion property", not "always retry" or "always retire". Where atomic retirement, actual absence or idempotency is unverified, recover the evidence or retain uncertainty. This is not a claim of field performance.

## Optional exact source check

`python -B scripts/evidence_bound_cues.py CONTEXT.json CUES.json MANIFEST.json ROOT --context-sha256 PIN --manifest-sha256 PIN`

- Context and cues use the unchanged existing cue-selection contract. The manifest is `{ "schema_version": 1, "sources": { "ref-id": {"path": "relative/local/file", "sha256": "raw-byte-digest"} } }`. All cue `source` and observation `ref` values must resolve to manifest entries. Context and manifest pins are hashes of canonical JSON (sorted keys, compact separators, UTF-8, finite values), independently admitted, not computed from untrusted incoming claims to bless them.
- Only trusted local directories and regular relative files are in scope. Paths that escape ROOT or use symlinks are not read. Do not feed secrets or unapproved private sources to this helper. It is not an adversarial filesystem sandbox.
- A changed/missing reference holds that cue for `SOURCE_REVIEW_REQUIRED`; preserve known out-of-scope and incompatible predicates. A missing contrary source does not silently become no counterevidence. Continue independent cues, retain the direct alternative and report genuine choice conflicts. A missing support is not falsity. This intentionally conservative byte-bound view can hold a still-valid theorem; ask Context Engineering for a separately reviewed retained-support route where exact bytes are unnecessary. Do not make this wrapper a mandatory memory gate.
- A match verifies declared source bytes, not semantic sufficiency, authority, independence, or a causal effect on model performance. It never executes a cue or changes native memory. The caller must still make the substantive decision.

Run the bundled unit tests and optional demonstration. Source: V1.4a phase archive SHA-256 `294eb350532e9e94486bc555583aaec00e0cc5a9f4e7d9656cd052df91823faa`, `references/OPERATIONS.md`, `portfolio/live_registry.json`, `evidence/source_replays.json` (service), and `staging/CANDIDATE.json`. The previous direct and integrated local screen both produced 33/33 correct outputs; no superiority was observed. All these are exposed development examples. Retain the direct method, not a universal prescription.

### Demonstration from the exposed EV01 service record

From the skill root run:

```bash
python -B scripts/evidence_bound_cues.py examples/evidence-bound/context.json examples/evidence-bound/cues.json examples/evidence-bound/manifest.json examples/evidence-bound --context-sha256 $(cat examples/evidence-bound/context-pin.txt) --manifest-sha256 $(cat examples/evidence-bound/manifest-pin.txt)
```

The example preserves a projected source excerpt with its original member hash; the old retry is counterevidence, the revision and collection operations are conditional options. The context is an explicitly declared model query, not a real user's live service state. Do not change pins to force a match.
