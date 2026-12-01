# Decision-linked unknowns register

Only use this expanded schema when several consequential uncertainties interact. In prose, a short table is enough.

| Field | Meaning |
|---|---|
| unknown_id | Stable scoped ID; do not reuse from a different project |
| exact_unknown | Testable or at least sharply stated missing proposition, including domain and quantifiers |
| kind | Epistemic, aleatory, preference, execution, unavailable source, or authorization; only first and source-based cases are within primary scope |
| evidence_locator_version | Inspectable exact source/version; `UNAVAILABLE` when not accessible |
| evidence_level | `OPENED_ORIGINAL`, `CHECKED_HERE`, `SOURCE_REPORTED`, `ASSUMED`, `MISSING` |
| dependent_decision | ID of the exact conclusion, milestone, choice or branch that could change |
| decision_sensitivity | `CHANGES`, `DOES_NOT_CHANGE`, `NOT_ASSESSED` and rationale |
| resolution_status | `UNRESOLVED_MATERIAL`, `SOURCE_MISSING`, `CONDITIONAL`, `NON_BLOCKING_FOR_THIS_DECISION`, `RESOLVED_IN_SCOPE`, `AUTHORITY_BOUNDARY`, `UNKNOWN_DEPENDENCY` |
| next_discriminator | One relevant lawful source, measurement or calculation, or `NONE_AVAILABLE` |
| nonblocking_branch | Work that survives current uncertainty |
| revisit_trigger | Concrete new evidence or decision that would justify reopening this row |
| owner | Applicable current domain or execution owner, not a newly asserted authority |

## Illustrative bounded case

- U1: whether raw vintage A predates the decision timestamp; `SOURCE_MISSING`; historical scoring blocked by a data-domain rule; separate algebraic analysis continues.
- U2: whether an optimization's result depends on the withheld vintage; `CONDITIONAL`; source provenance and modeling specialists own domain decisions.

Absence of the source cannot be counted as a failed experiment, and the ledger does not admit data automatically.
