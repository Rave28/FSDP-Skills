# Contract delta matrix reference

Use only rows that materially affect the requested workflow. Source identities and absence labels are first-class fields.

| Field | Required meaning |
|---|---|
| operation_id | Stable action requested, not merely a product name |
| old_host_version_source / current_host_version_source | Host, version if known, date, source locator, whether original opened |
| old_requirement / current_requirement | Exact action, argument, response or permission contract, or UNKNOWN |
| change_class | ADDED, REMOVED, RENAMED, ARG_TYPE, ARG_REQUIRED, RESPONSE_CHANGED, PERMISSION_CHANGED, SIDE_EFFECT_CHANGED, ERROR_CHANGED, NO_CHANGE, UNKNOWN |
| evidence_level | SOURCE_REPORTED, DOCUMENTED, HOST_DECLARED, LIVE_OBSERVED, UNVERIFIED |
| workflow_impact | Consequential operation and why this difference matters |
| permission_or_connection_gap | CONNECTED, NOT_CONNECTED, UNKNOWN, DENIED, NOT_APPLICABLE, always grounded |
| safest_available_fallback | Direct current action, sourced migration, scoped manual alternative, or NONE_VERIFIED |
| owner / next_exact_step | Owner of actual implementation and one feasible next task |

## Example: historical Codex expectation versus current access

Older run card states a Codex executable exists; the present environment does not expose that executable. Record `CURRENT_UNKNOWN` or `CONFIRMED_DELTA` depending on whether current host access was actually inspected. Do **not** assert a change in OpenAI's product API without an old verified surface; the difference might be host, permissions or installation.

## Example: parameter change

Old signed documentation requires `max_tokens`, current version-specific official documentation requires a renamed parameter. Record exact versions and the relevant migration step. When current host schema is unavailable, classify the new usage as DOCUMENTED_ONLY, not LIVE_OBSERVED.

## Changes are not permissions

A changed tool description cannot create authority. When a migration would send an email, modify repository files, launch compute, or read another account, require the actual current host mechanism and applicable approval rather than the historical capability record.
