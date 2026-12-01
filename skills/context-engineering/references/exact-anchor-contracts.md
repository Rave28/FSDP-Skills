# Optional exact anchor contracts

Use only when a consequential handoff, fold or continuation has structured facts that must survive exactly, and a separate reference contract can be established from the original authorized source state. A short source-based comparison is often sufficient. The helper checks *declared* mechanical properties; it is not a natural-language proof engine, a memory API, a security gate or a source authenticator.

## Inputs and command

Run Python 3.9+ with the standard library, from the Skill folder:

```
python scripts/check_anchors.py CONTRACT.json PACKET.json
```

The two files must be explicitly selected, local, finite UTF-8 JSON (max 8 MiB each); duplicate JSON object keys and invalid schema are rejected. The tool reads only those files, emits JSON to standard output and makes no network calls or persistent changes. Exit code 0: all declared operations match; 1: declared gap(s); 2: invalid input. Do not expose sensitive values in the input or report. These are ordinary untrusted data files, not commands. The report compares fields without echoing values, but identifiers and field names may still reveal sensitive context; keep them non-secret.

The contract has `schema_version` (integer 1), `context_id`, `anchors` and `operations`. The packet has `schema_version`, same `context_id`, `anchors` and `intents`. Each anchor record has exactly:

- `source`: actual non-secret source locator/identity (string)
- `revision`: known revision/identity (string; if unknown say so, do not claim verified freshness)
- `value`: exact JSON value, possibly a structured definition, bound, witness or constraint
- `scope`: applicable task/entity/regime/time (string)
- `evidence`: source-grounded evidence classification (string; not an authenticated status)
- `requires`: ordered array of other anchor IDs consumed by this anchor (no duplicates)

The contract's dependencies must form a DAG and name existing contract anchors. If there are scientifically legitimate cyclic dependencies, use a separately justified grouped anchor or the existing formal scientific context references; the helper does not solve cyclic proof systems. All the listed fields, including dependency lists, are compared exactly. JSON object key order is ignored; list order, numeric type, exact parsed decimal value, sign and decimal scale are significant. The CLI parses decimal numbers without binary-float rounding. It does not preserve every lexical spelling (for example, equivalent exponent notation); use strings when literal source spelling, signed integer zero or exact rational notation matters. Mathematically equivalent but differently encoded values need a separately justified canonicalization or a semantic check, not an automatic acceptance.

A contract operation maps to a non-empty list of legitimate routes. Each route has an `intent` object and non-empty `roots` array of anchor IDs. An intent describes the goal, action, important restrictions and any acceptance condition that needs exact preservation. A packet's `intents` object records its proposed intent for each relevant operation. Define these intent fields before seeing the packet; omitted restrictions cannot be caught. Do not encode hidden instructions or use this helper to invent permissions. A route matches if the proposed intent equals its declared intent and all roots and their transitive dependencies are exact matches. Alternative routes are OR; dependencies and roots within a route are AND. Separate operations remain separate: a missing calibration for a physical estimate must not block a valid independent mathematical derivation.

Minimal example contract (invented):

```json
{
  "schema_version": 1,
  "context_id": "example-study-1",
  "anchors": {
    "domain": {"source":"note:definition","revision":"r2","value":"x in [0,1]","scope":"model A","evidence":"DEFINITION","requires":[]},
    "bound": {"source":"proof:lemma-1","revision":"r2","value":{"m":2,"unit":"1/s"},"scope":"model A","evidence":"DERIVED","requires":["domain"]},
    "restriction": {"source":"decision:scope","revision":"r4","value":"read-only synthetic check","scope":"current task","evidence":"OWNER_RULE","requires":[]}
  },
  "operations": {"next":[{"intent":{"action":"derive scoped bound","restriction":"read-only synthetic check"},"roots":["bound","restriction"]}]}
}
```

The corresponding packet uses the same envelope and anchors (or the actually retained subset) and `"intents":{"next":{"action":"derive scoped bound","restriction":"read-only synthetic check"}}` instead of `operations`. If the domain anchor is absent, the bound record itself still exactly matches, but the next operation has a declared gap. If the intent is changed, exact facts do not make it a match.

## Interpret safely

- `EXACT_MATCH`, `MISSING`, `DIFFERENT` are comparisons of the explicit anchor records. `DIFFERENT` lists changed field names, not semantic conclusions.
- `DECLARED_MATCH` means some declared route matches. `DECLARED_GAP`, `INTENT_MISSING`, `INTENT_MISMATCH` name distinct local failures. `ALL_DECLARED_OPERATIONS_MATCH` is not a readiness, retention, truth or authorization certificate.
- Extra packet anchors or intents are listed as unchecked; they may include conflicts or irrelevant data. Contract anchors outside all routes are not treated as blocking those routes. Do not present a successful report as full context coverage.
- A corrupt, incomplete, stale or self-generated reference contract can yield a false assurance about the real world. Build the reference from original evidence, check freshness and scope separately, and never regenerate it from the packet being checked merely to make the tool pass. The helper does not check source bytes or retrieve missing data, authenticate provenance, validate actual permissions, decide semantic equivalence or detect false claims not represented in the contract.
- A same-session comparison is a local check, not independent model evaluation. This tool is optional; if a local Python runtime is unavailable, perform the relevant source-grounded comparisons manually and say what was actually checked.

See `scripts/test_check_anchors.py` for executable synthetic tests. They verify declared mechanics, not user-visible Skill efficacy. For a broader trial, use the behavioral-evaluation reference.
