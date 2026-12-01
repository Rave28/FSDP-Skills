# Recover publication, not the producer (EV04)

Use when a local producer has finished and an exact output was captured, but a later publication failed or is unconfirmed. Separate accepted task, immutable input and producer revision, captured output, destination receipt and actual consuming goal. A prepared request is not a completed effect. A missing or uncertain capture is not evidence of producer failure; do not issue another external attempt merely because publication is missing. For an uncertain external side effect, use authoritative reconciliation, idempotency or verified absence/quiescence within the current authority; a local file does not prove remote status.

## Local bounded operation

`python -B scripts/recover_local_publication.py ROOT intent.json capture.json --intent-sha256 PIN --capture-sha256 PIN`

The caller independently binds and authorizes the local root, the intent's exact file bytes and the actual captured file bytes. The intent contains `task`, `producer`, `revision`, `input_sha256`, `output` (a plain local filename); the capture contains `binding` (the same four task/producer/revision/input fields), `payload`, and `payload_sha256` (canonical typed JSON). The intent and capture command pins are raw byte hashes; the payload hash is canonical JSON. A source pin is not an authenticity or semantic guarantee. Validate domain meaning before applying the artifact.

The helper verifies the binding and writes the exact capture bytes to the declared output using a same-directory temporary file and atomic no-overwrite link when the trusted filesystem supports it. It never invokes a producer. Existing exact output is `ALREADY_PUBLISHED`; a different existing destination is `CONFLICT_RECONCILE` and is never replaced. A changed input or wrong revision is `REJECT_STALE_OR_INVALID_CAPTURE`. No capture gives `UNKNOWN_CAPTURE_RECONCILE_NO_RETRY`. If the local primitive fails, preserve the capture and reconcile. No fallback to an overwrite. This is limited to a trusted local directory; no claim of distributed transactions, hostile concurrent filesystem safety, power-loss durability, native ChatGPT model-request recovery, remote exactly-once effects or authority. Do not use for arbitrary external code execution or external effects.

## Evidence and use

In the V1.4a EV04 result the producer calculated the exact tilted matrix `Q=((3/8,5/8),(1/6,5/6))`. A destination directory caused a real `IsADirectoryError` on publication; the original capture remained valid. After the fault was removed, publication recovered from the same result with producer count one. The current helper generalizes the narrow publication operation and refuses conflicting existing output rather than replacing it. Unit tests cover an actual destination conflict, injected link failure followed by real local publication, wrong revision/input, unknown capture and tampered payload. These are model-local checks. Do not infer a remote exactly-once guarantee. If the target changes, preserve unaffected results, use consumer intent binding for the replacement, and return to the parent task instead of repeating the producer.

Source: V1.4a `evidence/recovery_results.json` (EV04), `PHASE_RESULT.md`. Use only if a material recovery need exists; keep normal direct execution and existing workfront/trajectory contracts unchanged.

### Exposed fixture

Copy `examples/captured-result/` to a new authorized scratch directory. Run the helper against that copy with the two bundled raw-byte pins (`intent-pin.txt` and `capture-pin.txt`). It publishes `published.json`; a repeat returns `ALREADY_PUBLISHED`. The fixture is a projection of the original captured EV04 payload and binding into the new input schema, not a new calculation. Keep the original example unmodified.
