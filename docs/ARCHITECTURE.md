# Architecture and evidence model

```text
skills/<name>/SKILL.md
skills/<name>/agents/openai.yaml
skills/<name>/references/       # selectively loaded domain operations
skills/<name>/scripts/          # reviewed deterministic helpers
skills/<name>/examples/         # nonprotected examples
skills/<name>/tests/            # local regression tests where supplied
catalog/README.md               # generated discovery index
catalog/library.json            # selected owner, source, status, file digests
provenance/initial-import.json  # source archive identities and holds
tools/library.py                # offline check, reindex, package, import
tests/                           # repository-tool tests
docs/                            # workflow, constraints and source index guidance
.github/workflows/               # bounded static CI
```

The catalog owns the selected repository snapshot, not the native installed version. Its ADMITTED status means admitted development source, never installed or generally validated. HOLD means not in the active source tree, with a specific recoverable reason. BOOTSTRAP_EMPTY is valid infrastructure, not library completion. Git history retains complete revisions after admission; external raw sources and prior versions remain in the owner's archive. Do not attach historical ZIPs to every update.

Use original archive SHA-256 and inner package SHA-256 when known. Preserve byte-distinct variants and explain why a selected source is used. Current mount snapshots are separately identified and are not reconstructed original ZIPs. Record actual local tests and their exact scope, unresolved dependencies and whether a function is implemented, proposed, or supported by historical evidence. No invented chronology or independent model runs.

## Skill anatomy

The directory and the `name` in YAML frontmatter must match. Use a short lower-case,
hyphenated name and a `description` that states the task, activation cues and any
important nontriggers. Keep the main instructions short enough to read on use.
Put decision steps, expected outputs, assumptions and adverse cases in the Skill.
Link detailed theory, worked examples and optional implementation contracts from
`references/`, `examples/` or `scripts/` so an agent can load them on demand.

The repository requires `agents/openai.yaml` for OpenAI display metadata. Other
Agent Skills readers primarily use `SKILL.md`. Declare required resources in the
Skill and pin optional script dependencies in a manifest where practical. Keep
paths relative to the Skill, especially for standalone installation. Use synthetic
or explicitly redistributable inputs and state the evidence each example supplies.
[Agent Skills specification](https://agentskills.io/specification)

The [generated catalog](../catalog/README.md) reads source frontmatter, OpenAI
metadata, tracked resources and the existing reconciliation schedule. It does
not replace the exact-file catalog. After changing any inputs, regenerate it
with `python -B tools/catalog.py generate`. CI rejects a stale index and checks
portable metadata and relative file links alongside the existing structural checks.

The generator also updates the README directory, each Skill guide's marked
section, and the Explorer's JSON indexes. Keep original prose outside the
generated markers. Related Skills use category membership and shared terms
from source descriptions. `tools/build_site.py` stages only the Explorer's
HTML, scripts, indexes and original assets.
