# Architecture and evidence model

```text
skills/<name>/SKILL.md
skills/<name>/agents/openai.yaml
skills/<name>/references/       # selectively loaded domain operations
skills/<name>/scripts/          # reviewed deterministic helpers
skills/<name>/examples/         # nonprotected examples
skills/<name>/tests/            # local regression tests where supplied
catalog/library.json            # selected owner, source, status, file digests
provenance/initial-import.json  # source archive identities and holds
tools/library.py                # offline check, reindex, package, import
tests/                           # repository-tool tests
docs/                            # workflow, constraints and source index guidance
.github/workflows/               # bounded static CI
```

The catalog owns the selected repository snapshot, not the native installed version. Its ADMITTED status means admitted development source, never installed or generally validated. HOLD means not in the active source tree, with a specific recoverable reason. BOOTSTRAP_EMPTY is valid infrastructure, not library completion. Git history retains complete revisions after admission; external raw sources and prior versions remain in the owner's archive. Do not attach historical ZIPs to every update.

Use original archive SHA-256 and inner package SHA-256 when known. Preserve byte-distinct variants and explain why a selected source is used. Current mount snapshots are separately identified and are not reconstructed original ZIPs. Record actual local tests and their exact scope, unresolved dependencies and whether a function is implemented, proposed, or supported by historical evidence. No invented chronology or independent model runs.
