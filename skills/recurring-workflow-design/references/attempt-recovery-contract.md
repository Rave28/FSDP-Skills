# Local computation attempt recovery (v1.2-local)

## Use and semantics

Use this optional helper only when a durable attempt boundary changes whether a pure local computation should run again. It supports a trusted coordinating host, not untrusted agents, remote provider retries, an automation scheduler, or arbitrary side effects. Preserve the existing `replay.py` and `batch_projection.py` effect semantics. Do not use a database of declared captures as a substitute for an independently observed external outcome.

- Identity: a slot, exact revision, producer identity, SHA-256 of the actual input, independently admitted acceptance-contract SHA-256, and Boolean `pure_replay_safe`. `admit` accepts an explicit previous revision for a new head, never reactivates an older duplicate, and rejects changing a request under an existing revision. Pin the producer's dependency closure if its behavior depends on other files. Source admission and current authorization belong to the host.
- `claim(slot,revision)` records an attempt generation before actual dispatch; a claim is not a receipt. The caller performs the pure computation. `capture` records immutable raw bytes (max 4 MB) for a known generation. A repeat with identical bytes is a duplicate; conflicting bytes are refused. Late and cancelled captures are historical.
- `publish(slot,revision,generation,contract_sha256,validator)` requires the exact current generation and contract, verified captured bytes, and a caller-provided pure validator returning exactly True. The transaction rechecks the head, state and bytes after validation. A validation failure does not erase the capture. `ALREADY_PUBLISHED` is passive idempotent reuse under the same admitted contract, not a new validation. If the validation meaning changes, admit a new revision. The helper cannot prove that the caller's validator implements the correct contract.
- `result` is passive and exposes only a published current result by default; `historical=True` permits explicit historical reads. `retry_pure` requeues a current unresolved attempt only if no raw bytes were captured, the old attempt was actually stopped, and the original plus current policy permit pure replay. It does not itself run anything. `cancel` fences current publication without asserting remote cancellation. `snapshot` is a local diagnostic projection with request/attempt/event identities, not an authenticated trace.
- `observe_file(path,expected_sha256,quiescent)` compares actual local file bytes to an independently pinned digest. On the trusted disposable path: MATCH, CONFLICT, ABSENT_UNKNOWN, ABSENT_QUIESCENT or UNRESOLVED. A missing file with a live writer cannot prove nonapplication. A matching file does not prove how many writes occurred. Path parents and concurrent changes must be controlled by the caller. This is not an adversarial filesystem isolation boundary.

## Minimal example

```python
from attempt_recovery import Journal, sha, observe_file
# Choose actual inputs, producer closure and acceptance contract independently.
request = dict(slot="report", revision="r1", producer="local-example-v1",
               input_sha256=sha(b"2+2"), contract_sha256=sha(b"exact bytes 4"),
               pure_replay_safe=True)
with Journal("attempts.sqlite") as j:
    j.admit(request)
    generation = j.claim("report", "r1")
    # Local computation occurs here, not inside the journal.
    j.capture("report", "r1", generation, str(2+2).encode())
# Recovery from captured but unpublished response. No new computation.
with Journal("attempts.sqlite") as j:
    assert j.publish("report", "r1", generation, request["contract_sha256"],
                     lambda raw: raw == b"4") == "PUBLISHED"
    assert j.result("report", "r1") == b"4"
# A separate destination check is still required before admitting an effect.
```

Run `python -B -m unittest discover -s tests` from the skill directory. For a complete local report-cycle exercise see the W037E development package. It uses actual disposable file writes and stopped child processes, not actual provider or remote side effects.

## Limits and selective reuse

SQLite transactions fence publication of the local result, not provider calls, destination writes, external side effects, permissions, or delivery. The caller owns quiescence, actual dispatch, the independently chosen contract, and source-event admission. Keep old history; distinguish a current successful result from an earlier identical number that belongs to another input. Do not retry after an uncertain side effect merely by using a new request ID. Preserve known independent work when a dependent report is invalidated. Native automation must be requested, available and observed; do not create it simply to test the local helper.
