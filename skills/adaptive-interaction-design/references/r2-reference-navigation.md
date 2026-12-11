# Optional R2 source-bound knowledge navigation (V2.18 reference profile)

Use only for an explicitly relevant request to explore/select several knowledge routes in an owner-admitted, verified R2 research packet. For one already known source, a current exact result, an ordinary answer, or an admitted prompt menu, use the direct path or existing AID behavior. Do not create a mandatory navigation pass or new source roadmap. The R2 packet and its separately obtained receipt remain external references, not installed assets.

- Establish current goal, destination, allowed scope and source pin independently. Verify the actual R2 bytes with the reviewed original `bundle_tool.py` (its full `verify` returns the verified report and exact-member resolver). The reader is a local archive tool, not a provider registration. Keep the original archive intact. Read the route and knowledge indices through this resolver. Do not infer the current availability of the private COC dependency or scientific truth from source integrity.
- Present the chosen conditional routes and records, their evidence status, original locators, limits and direct bypass. Do not automatically select every source or promote the 18 prospective cases. Select actual relevant records. The optional `scripts/r2_reference_navigation.py:preview` groups identical exact locators and retains selected records outside changed route scope separately. Equal bytes at different locators retain distinct provenance. Payload byte totals are selected uncompressed bytes, not transfer, latency or model cost; the selected primary handles do not prove scientific sufficiency. Related sources require explicit inclusion.
- For a meaningful batch read, rebuild the exact preview from independently current intent and the admitted index; use `consume` with the already reviewed resolver, or read directly if simpler. A stale selection performs no resolver call. Check payload pins, preserve verified partial bytes separately, and route their domain admission to the existing Studio/receipt owner. Do not replay an old action or modify any source, prompt registry, Memory, skill, or external state. Apply existing evidence-role/exposure and authorization gates before a consequential read; this pure projection is not an access checker. No new persistent store.
- For an explicitly requested candidate-prompt preview, reuse `prompt_library.menu` and `resolve` with the exact V9 reference registry and separately admitted scope. Keep the candidate registry separate from the user's live personal registry and the 24 ESCD operation contracts. Preview exact locale/body/entry pin; no automatic execution or merge. Preserve direct prompt text fallback.
- A native multi-selection view can be authored using the host's actual controls; or build the local read-only HTML workbench with `scripts/build_r2_reference_workbench.py`. The generator accepts a reviewed exact-member resolver, not an arbitrary downloaded program. The workbench displays local metadata and candidate prompts, retains out-of-scope selections, and prepares copyable selection requests; it does not read the archive, submit a request, run research code or save Memory. Re-admit the selection and source on the real consuming action. Use text if the UI is unavailable. Do not claim actual rendering or user-study evidence from fixture tests.

## Direct use with the original reviewed R2 reader

After independently checking the bundle and receipt and reviewing the supplied reader, use a local Python process with the verified skill scripts and reviewed reader on its explicit import path. For example, with `blob` read from the admitted archive and `expected_sha256` from the external receipt:

```python
import bundle_tool, json
from r2_reference_navigation import preview, consume
from build_r2_reference_workbench import build
report, resolve = bundle_tool.verify(blob, expected_sha256)
routes = json.loads(resolve('INDEX/DEVELOPMENT_ROUTE_INDEX.json'))
records = json.loads(resolve('INDEX/KNOWLEDGE_LOCATORS.json'))
# Current goal and selection are independently supplied by the user/consumer.
v = preview(expected_sha256, routes, records, current_routes, current_records)
# Optional only after current scope and access review:
result = consume(v, expected_sha256, routes, records, current_routes,
                 current_records, False, resolve)
html = build(expected_sha256, resolve, current_routes, current_records)
```

Use the original reader's selective `read` when only a known pinned path is needed. Full `verify` and selected-path verification have different coverage. The existing verified resolver is often the strongest direct local baseline when data are resident. Compare total retrieval/setup/verification/execution/readback costs under matched output and evidence requirements. Do not advertise speed gains from reference grouping or a prepared UI alone. All source cases C01-C18 remain prospective in R2 unless explicitly and separately executed in the receiving project.
