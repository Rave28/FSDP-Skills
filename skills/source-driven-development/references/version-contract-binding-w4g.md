# Version and contract binding

Use when implementation depends on a material version, host or interface distinction. Record only the dimensions that affect the requested code or decision.

## Establish the source identity

| Claim | Relevant source | Limit |
|---|---|---|
| Permitted dependency range | Manifest / dependency declaration | Not resolved or installed version |
| Resolved versions | Relevant lockfile, workspace resolution | May not match running deployment |
| Installed/runtime version | Actual package metadata, interpreter/runtime or deployment observation | Scope to the environment inspected |
| Documented API | Official reference matched to version, SDK types/schema, release/migration notes | Not evidence of successful execution |
| Available tool | Current host's exposed schema and actual connector availability | Not automatically connected credentials or authority |
| Observed operation | Authorized actual call/test and result, with target identity | Bounded by the path, arguments and environment checked |

Example: a manifest permits `^1.4.0`, its lockfile pins 1.4.2, and the current process reports 1.5.0. The actual process and lockfile disagree. Inspect why before claiming compatibility; do not choose a new API solely because the latest documentation contains it. If only the lockfile is available, target the locked build conditionally. Check deployed runtime independently when making deployment claims.

## Contract delta and adaptation

For the affected operation, capture old and current source identifiers and versions, input types/units, required/optional arguments and defaults, output meaning, errors, idempotency/retry semantics, authentication, permission scope and external side effects. Use `NOT_DOCUMENTED`, `UNAVAILABLE_HERE`, `DOCUMENTED_ONLY`, `OBSERVED`, or a more precise label; absence in one schema is not proof of global removal. Where old source is missing, do not invent a confirmed delta.

A producer's typed response is useful only if it supplies the consumer's required semantic property. Example: an old client returns a confirmed commit identifier and a new client returns only an accepted job identifier. Both return strings; replacing one with the other does not establish completion. Adapt to obtain actual completion evidence through an authorized documented status operation, or mark the action pending/unknown. Do not blindly retry after an uncertain side effect. A typecheck is insufficient to certify semantic equivalence.

Keep local interface invariants, allowed action semantics and failure behavior. If a documented migration changes a public contract, record its intentional delta, affected consumers, compatibility/rollback constraints and check. Source-driven development implements the scoped repair; the contract-drift specialist can establish a detailed old/new comparison, and actual host controls decide what may be invoked. Use direct work when the existing evidence is sufficient.
