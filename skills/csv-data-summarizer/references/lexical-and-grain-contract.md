# Lexical profile and grain contract

Input: UTF-8 (optional BOM), comma-separated CSV, unique nonempty headers, fixed-width nonblank records. Python's CSV reader handles quoted commas and multiline fields. Truly empty physical records are counted and skipped, not mistaken for a row containing empty fields. Quoted empty and unquoted empty are not distinguished by this representation; retain original bytes if that distinction is material. A header-only source has state HEADER_ONLY and undefined missing rates. Duplicate headers and short/long nonblank rows fail with a message. The helper loads the file in memory: use scoped queries/streaming tools for very large files and do not expose it as a network service.

Example schema:

```json
{"key":["record_id"],"columns":{"record_id":{"kind":"identifier"},"region":{"kind":"category"},"amount":{"kind":"number","missing":[""],"unit":"kWh"}}}
```

Unspecified columns are text. Missing tokens are matched literally, default `[""]`; specify `[]` for no missing tokens, or a declared list. Kinds: `text`, `identifier`, `category`, `number`. The key uses original lexical values. A numeric column reports exact rational sum/mean/min/max of finite decimal tokens, or null for no values; fractional values are serialized as strings. It never validates that all values really share the declared unit. Number statistics do not establish physical meaning, business definitions, or causal relations. Missing-rate rational strings refer to records, not cells or time periods. Raw value counts in JSON may be high-cardinality and sensitive; select only necessary fields for downstream reports, never forward the entire profile merely because it exists. No automatic date coercion; use a domain-specific time analysis when needed. Optional numeric histograms are approximate visualizations using finite floats; charting is not proof of exactness.

## Grain example

The same skill can be read in two distinct cycles. Preserve `(skill_uri, cycle)` as the observation-record key. Historical snapshots may repeat this record; compare all material fields before deduplication. Keep the number of unique skill URIs, the number of skill-cycle observations, and the number of snapshot copies separate. A missing local hash is not a negative observation of host availability. No host auto-activation claim follows from a recorded explicit read.

## Export

Never coerce an ID to a number or interpret `=...` in a source label as a spreadsheet formula. Preserve missing vs observed zero explicitly. Reopen actual final files and compare material anchors against the source. A valid file container does not validate the underlying metric. Any connector/import/export requires a separately appropriate target and permission; this local helper never connects to services.

## Explicit row-unit label check

A numeric column may optionally declare `unit_column`, naming a distinct source column, and a nonempty `unit` string. For every nonmissing numeric token the row's literal unit label must equal the declared unit and must not be a declared missing token in the label column. Reject the profile before summing if any such row fails. Missing numeric rows do not contribute a unit observation; a header-only or all-missing measure gives NO_OBSERVED_VALUES. A successful declared label check gives DECLARED_ROW_LABELS_MATCH. It does not authenticate a sensor or prove that the recorded value was measured in that unit. Explicit conversion, per-unit grouping or a joint uncertainty model requires a separate justified source transformation. Preserve the existing lexical, key and missing-token rules; no new default inference.
