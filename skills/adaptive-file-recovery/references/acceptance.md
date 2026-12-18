# Acceptance and evidence

## Keep states independent

| State | Meaning |
|---|---|
| DISCOVERED | Locator, metadata or candidate found |
| CONTENT_READ | Relevant text/pages were actually read; not necessarily original bytes |
| TRANSFER_RECEIPT | Provider reports an artifact/path; bytes still unverified |
| LOCAL_BYTES_OBSERVED | Actual readable local bytes, computed size and digest |
| STRUCTURE_CHECKED | Declared format checks completed within scope; no authenticity or safe-execution claim |
| EXACT_PIN_MATCH | Actual bytes match independently admitted reference hash (and size if declared) |
| SOURCE_BOUND_UNPINNED | Strong source/revision binding; no independent hash pin available |
| VERIFIED_ORIGINAL | Required target, provenance/identity, actual bytes and required format checks all supported at the declared evidence level |
| QUALIFIED_SUBSTITUTE | Actual alternate representation/revision admitted only for explicitly narrower purpose |
| DELIVERED_VERIFIED | Exact final current-session artifact inspected and link correctly bound |
| PARTIAL / BLOCKED | Missing target property; exact observed reason |

Do not label a user-supplied digest as independently authenticated; it is a reference pin. A match does not prove that a particular remote event caused the bytes. No digest means unknown byte equality to a historical object, not necessarily a bad document. Where a trusted official current source unambiguously binds a public artifact, record that source-backed identity separately from pin matching. A successful return code is not a complete target acceptance decision.

## Local helper

```
python -B scripts/recovery_checks.py PATH --sha256 INDEPENDENT_PIN --size EXPECTED_BYTES --format zip --member README.txt --member data.csv
python -B scripts/recovery_checks.py PATH --format pdf
python -B scripts/recovery_checks.py --event SEARCH_NO_HIT
```

Use only for a known, authorized, stationary regular file; not a file discovery or URL crawler. Defaults bound bytes read (128 MiB), total expanded ZIP data (256 MiB) and member count (10,000); adjust only for a justified known artifact. The helper checks actual bytes, a supplied pin, bounded ZIP structure/CRC and required members, and shallow PDF signature/end marker. `PIN_MATCH_FORMAT_NOT_CHECKED` and `PIN_MATCH_SIGNATURE_ONLY` are not full structure verification. `STRUCTURE_CHECKED_IDENTITY_UNRESOLVED` is not exact historical recovery. Unknown format is `any`, no structure claims. The helper detects some common hostile ZIP features but cannot establish that an archive is safe. It does not parse PDFs, scan malware, certify trust, read credentials, access network or extract members. Use format-specific QA. On unsupported or failed check, preserve the file and state what was not checked.

## Attempt record

For a simple recovery, a short trace is sufficient. For important or disputed file recovery, retain target, scope, representation, expected identity/pin, source/version, route/operation, authorized condition, observed response and timestamp if available, next selected action, receipt path, actual local path/size/hash/structure, acceptance state, uncovered scope and exact blocker. Never record sensitive URL credentials, session tokens or unrelated inventory entries in an export. Keep rejected candidates separate. Record source-reported evidence as such.

Receipt handling: bind returned reference/path/version and inspect that path. Preserve initial path missing versus actual permission error; bounded reinspection may succeed. Do not synthesize bytes, infer latency or claim fresh transfer from a preexisting path. Cross-session/account verification requires actual receiving-scope observations and is not implied by this local result.

## Final result

State success at the required level, actual source and version, actual file link if verified, relevant digest and size, and critical route failures/remaining uncertainty. If no actual file was recovered, do not create a placeholder download. If a user asks for a different representation and permits conversion, label the new artifact and provenance; never name it the original. For a persistent deliverable use existing authorized persistence rules and verify after final write; distinguish local integrity from save, same-session retrieval, cross-session retrieval and cross-account retrieval.
