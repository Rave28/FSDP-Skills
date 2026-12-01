# Scoped authorization ledger format

Use a separate row per human decision/event and per materially different action scope. An approved item may be later amended, but its historical row is never overwritten.

| Field | Required meaning |
|---|---|
| action_id | Stable operation and resource, e.g. PR-A/merge, not the whole project |
| actor_and_authority_source | Named human/project role if evidenced; otherwise UNKNOWN |
| source_statement_locator | Exact accessible source/version/time, or quoted user input already in current conversation |
| event_time | When the decision happened if known; distinguish from when the record was saved |
| target_resource_account | Exact repository/document/app/account/workspace, when provided |
| allowed_actions | Literal action scope; no inferred successors |
| excluded_actions | Explicit no-go surfaces and protected operations |
| conditions | Preconditions, required checks, time bounds, designated owners |
| delegation_limits | Whether onward delegation is explicitly allowed; otherwise UNKNOWN/NOT_RECORDED |
| revocation_or_expiry | Exact event or date, or NOT_STATED |
| supersedes | Prior event(s) demonstrably amended/revoked, or NONE_PROVEN |
| record_confidence | DIRECT_CURRENT_SOURCE, HISTORICAL_SOURCE, USER_REPORTED, SUMMARY_ONLY, UNVERIFIED |
| action_match_status | RECORDED_IN_SCOPE, EXPLICITLY_EXCLUDED, REVOKED_OR_EXPIRED, NO_MATCHING_RECORD, UNRESOLVED |
| host_permission_state | ALLOWED_OBSERVED, DENIED_OBSERVED, NOT_CHECKED; separate from human consent |
| responsible_owner / next_exact_step | The actual project/host actor and one bounded follow-on |

## Safe worked contrast

Event 1: Owner approves an analysis of repository R, branch A only. Event 2: Owner says "proceed" in a discussion that clearly continues that analysis. Proposed action: merge branch B or publish the report. Neither event supplies a matching explicit grant. Record `NO_MATCHING_RECORD` (or `EXPLICITLY_EXCLUDED` if publication was explicitly forbidden). Do not write the merge command as authorized.

Event 3: Later owner explicitly authorizes publishing named artifact C with the necessary conditions. Append Event 3 and reassess only publication of C; do not alter Event 1 retroactively or authorize all future publication.

## Evidence boundary

Ledger rows are attributed statements, not verified identity tokens. Never copy credentials or authentication secrets into a ledger. Host permission may still deny a recorded approval; a successful host call is not, by itself, evidence that the human granted a broader permission than their recorded scope.
