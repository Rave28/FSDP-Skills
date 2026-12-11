# PKCA-source-view/1 — independently bound selected-source intake

Optional PKCA-004 receiver function for consequential continuity when exact selected slots and retained records must be compiled from already reviewed JSON originals or admitted exact JSON member copies. Prefer a direct source reading when enough. Use Context Continuity/FAR for actual source discovery and byte retrieval, not this helper. No new storage system, no instruction parsing, no external action.

## Independent input

Before reviewing a sender snapshot, establish the current receiving purpose and applicable authority from the owner/current project, and separately inspect the relevant originals. Define a contract and independently pin its canonical JSON with `pkca.digest`. The expected pin must come from the receiving authority/review process, not a digest computed over an untrusted sender's contract. The helper cannot authenticate that independence. `binding` is the exact six PKCA fields `{scope,project,branch,goal,roadmap,checkpoint}`. A reviewed portable alias is not a native identifier. Historical source identity does not establish current project authority. If a goal or checkpoint changed, bind the new reviewed view; retain older records by distinct IDs, never rename them to live facts.

Contract shape (exact fields):
- `schema`: `PKCA-source-view/1`.
- `binding`: six nonblank strings as above.
- `sources`: map of selected source IDs to `{path,sha256,size,locator,lane,checkpoint,role,identity}`. `path` is a reviewed root-relative exact local JSON path; locator identifies the actual source/revision/member chain as observed. `sha256` is the independently checked digest of actual raw JSON bytes; `size` exact. `lane` is `[scope,project,branch]`. `role` is `CURRENT` for the target checkpoint or `HISTORICAL` for a distinct checkpoint of this same reviewed lane. `identity` is a nonempty list of `{path,value}` assertions against actual source identity fields (nonblank string values). These assertions are reviewed by the caller; do not assume equality of names proves lineage. Resolve exact source/revision and content access separately. The current version is deliberately single-lane. Cross-project knowledge enters through the existing separate admission contracts, never as a historical or live write here.
- `slots`: map from selected current slot IDs to `{source,path}`. Only CURRENT sources may supply live slots. A path is a typed list of object keys and nonnegative array indexes; no wildcards or code. Select actual relevant fields, not protected/unneeded source content. Omitted vs explicit null are distinct.
- `records`: map of stable record IDs to `{source,path,kind}`; include important historical/negative/protected records under distinct identity and provenance. Scope is selected, not full-corpus. All selected record IDs are required for a full selected snapshot. No claim of knowledge beyond the selectors. Do not expose reserved content; source reports remain `SOURCE_REPORTED` even when their bytes are verified.
- `required_nonnull`: subset of slot IDs whose actual known value is necessary. Other selected fields may faithfully contain null (unknown). No default zero, no physical/learner/field validation inferred from a status string.

Run from a candidate skill root:

```
python -B scripts/pkca_source_view.py AUTHORIZED_SOURCE_ROOT reviewed-contract.json --contract-pin INDEPENDENT_CANONICAL_SHA256
python -B scripts/pkca_source_view.py AUTHORIZED_SOURCE_ROOT reviewed-contract.json --contract-pin INDEPENDENT_CANONICAL_SHA256 --received proposed-snapshot.json
```

Standalone suite uses `core/pkca_source_view.py`. The caller independently admits the directory and sources; this is local trusted filesystem code, not a hostile-storage ingestion service. A maximum of 128 declared sources, 16 MiB per file, 128 MiB total, 4096 selectors and selector depth 48. Only needed exact paths are opened; refuse traversal and symlink path components. Decode strict UTF-8 JSON with duplicate-key/nonfinite rejection. Verify size and raw digest against exactly the bytes parsed. Failed source/field availability leaves that slot or historical record unresolved rather than inventing its value.

## Result and integration

`SOURCE_VIEW_COMPILED` includes compatible `{binding,slots,records}` snapshot and digest; `SOURCE_VIEW_PARTIAL` gives available verified-source values and named unresolved fields with no admitted snapshot/digest. Partial historical gaps do not erase current observations, nor authorize dependent work. `review` additionally returns `SOURCE_VIEW_MATCH_DECLARED`, `RECEIVED_VIEW_MISMATCH` (including known field/record names omitted even if source missing), or `RECEIVING_SOURCE_HOLD`. It never turns a hold into a complete view using unverified sender values. A valid source-bound snapshot can serve as input to original PKCA/2 and PKCA-reentry/1, if their independently reviewed lineage/base/record-inventory obligations are met. The output only establishes exact selected projection correspondence to named local bytes. It does not prove source statements, whole raw corpus, semantic sufficiency, native identity, real consent, current policy, future access or actual model understanding. Domain owners retain those checks. Preserve the original source files and older results. Use current authority and actual independent dependencies to decide further work.

## Examples and observed limit

The PKCA-004 development bundle contains exact raw EDU-ECK status JSONs and two admitted GES member copies from COC; no reserved assessment keys, no scientific simulation rerun. Fixture selection is historical and cannot govern those projects now. EDU reports zero independent model and learner observations at 16B; GES reports unknown physical quantities and preserved modular route at 028. A nonnull physical data requirement holds on the actual null. The comparison used the same reviewed contract and files in separate fresh local Python processes, against a strong direct standalone implementation, not separate ChatGPT sessions. The two implementations are same-context authored and have shared selection assumptions. No causal, efficiency or behavioral advantage from equal local outcomes.
