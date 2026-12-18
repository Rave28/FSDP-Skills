# Anchor matrix: cross-artifact semantic invariants

Use this reference when artifacts disagree in versions, measurement units, timing, or status. Avoid a fixed enormous checklist: select consequential shared anchors for the requested question.

| Anchor family | Typical comparison | False-positive control |
|---|---|---|
| Identity / scope | Product, experiment, model, release or region | Two different scenarios may intentionally differ |
| Measurement definition | Index, GDP, stock, flow, count, denominator | Similar labels do not establish equal quantities |
| Numeric value | Value, unit, rounding, normalization, uncertainty | Convert only under explicitly stated assumptions |
| Temporal scope | Event time, observation time, publication time, timezone | A later revision may be valid for a *different* as-of question |
| Source provenance | Document revision, raw-value path, commitment or hash | Repeated summary is not independent confirmation |
| Logical constraints | Assumption, precondition, formula, theorem domain | A derived result may be conditional, not a universal claim |
| Status / authority | Planned, completed, locally checked, approved, released | A report about a prior state does not supersede owner decisions |
| Public/technical claim | Buyer claim, abstract, documentation, dashboard | Different audience can simplify, but not change meaning |

## Matrix row example: inconsistent semantics

| Field | Value |
|---|---|
| `anchor_id` | A-INDEX-01 |
| `expected_relation` | Label and model variable refer to the same measured quantity |
| `artifact_and_locator` | Model README: exact location required; dashboard caption: exact location required |
| `observed_value_or_claim` | "Illustrative activity index" versus "GDP" |
| `normalized_value_and_rule` | No lawful equivalence established; leave distinct |
| `version_or_time_scope` | Record only inspected versions |
| `source_role_or_authority` | Model definition vs downstream publication; project owner resolves |
| `classification` | CONFLICT |
| `decision_impact` | Downstream chart may misrepresent economic meaning |
| `repair_owner_or_missing_source` | Obtain project-approved variable definition and correct downstream label if warranted |

## Matrix row example: intended difference

A 2026 Q1 report uses source vintage V1, while a later retrospective report explicitly uses revised V2. If they label their distinct as-of conditions, classify `INTENDED_DIFFERENCE`, not a numerical error. If either omits the source vintage while making an as-of claim, classify `UNRESOLVED` pending the original publication record.

## Handling absence

`NOT_INSPECTED`: the artifact was referenced but not opened. `UNRESOLVED`: compared content was inspected but equivalence, authority or required context is insufficient. Never turn missingness into a fabricated value or blanket PASS.

## Authority-chain consistency

For a consequential claim tied to a designated decision/evidence chain, add these columns to the existing anchor matrix only where needed:

| Field | Meaning |
|---|---|
| Claim and subject | Exact claim, version, environment, cutoff and scope |
| Governing rule | Source locator specifying who or what can establish that claim; missing rule stays unresolved |
| Source role | Decision record, eligible witness, derived representation, non-authoritative copy, history, simulation, unknown |
| Dependency binding | Actual prerequisite IDs/revisions, transformations, exclusions, and required qualifications |
| Divergence | Conflict, stale input, copy mistaken for authority, circular support, ambiguous precedence, or no material divergence |
| Change provenance | Observed manual edit, evidenced verifier refresh, non-authoritative output refresh, unchanged bytes, or unknown |

Discover authorities from the current applicable policy/contract and original records, not a fixed folder convention or a source claiming to be authoritative. Test whether each derivative remains both semantically faithful and eligible under that rule. Missing provenance is not proof of fabrication. Identify precisely which dependent claims must be reconsidered when a source changes; a verified refresh is a change, not untouched evidence. Preserve the original record and propose the smallest authorized correction at the appropriate owner. Do not make an outward packet a new authority; do not demand a separate sign-off if the actual contract requires none.

### Worked routing and adverse cases (illustrative, not project evidence)

- **Agreement without authority:** A validation report for version B is green. A release summary and exported dashboard both say "approved", copying a simulation for version A. The governing rule requires a designated decision record for B. The artifacts agree with each other but their approval claim has unresolved or contradicted support (depending on whether the required record is missing or explicitly refuses approval). A successful B validation remains a valid scoped observation.
- **Legitimate different scopes:** The research report clearly labels an A simulation; the B decision record and outward summary explicitly bind B. The different result is not a conflict unless a shared invariant is violated.
- **Changed evidence:** A verifier regenerates an eligible report with a new digest but identical displayed score. Record the refresh and recheck dependent claims governed by that revision; do not presume the scoring change, authorization or human decision has changed. An unobserved change mechanism stays unknown.
- **Alternative legitimate authorities:** If the contract assigns distinct authorities to technical verification and commercial approval, retain both with their independent scope. Do not force a single winner or derive one grant from another.

For a single unsupported scientific proposition use evidence-claim-lineage; for a criterion-by-criterion readiness assessment use acceptance-evidence-trace. This lens owns cross-artifact authority and dependency consistency, not certification or decision rights.
