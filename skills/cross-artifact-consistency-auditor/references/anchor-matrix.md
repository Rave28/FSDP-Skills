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
