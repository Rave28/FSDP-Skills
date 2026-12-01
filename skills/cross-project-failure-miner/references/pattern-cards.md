# Episode and failure-pattern card formats

## Episode record (one real episode, multiple sources possible)

`episode_id | project | task/goal | event_time | source_identity/version | opened_original? | expected | observed | corrective_action | outcome_status | confidence_boundary | duplicate_group`

Status values: `CONFIRMED_IN_OPENED_SOURCE`, `SOURCE_REPORTED`, `OWNER_REPORTED`, `INFERRED`, `UNKNOWN`. These label evidence about an event, not model quality.

## Pattern card

`pattern_id | independent_episode_ids | common_conditions | causal_mechanism_hypothesis | rival_mechanism | consequence | correction_evidence | validity_conditions | countercase | source_refs | transfer_status | owner_action`

### Example A — stale status, hypothetical

Two genuinely distinct projects each received an old summary after a later recorded owner decision. The similar *symptom* is selecting the wrong next task. A candidate shared mechanism is promoting the summary's "next step" above later source authority. A countercase is a project where the old report is the only authoritative surviving record. Remedy: confirm precedence for the current project before executing. This is a **candidate cross-project lesson**, not permission to change either project.

### Example B — copying one episode is not recurrence

The same checker log is included in two archival ZIPs and quoted in a third chat. All copies share the original run ID. Record `episodes=1`, `source_copies=3`; do not claim three independent reproductions or a generalized failure frequency.

### Example C — correction is not established by plan

A postmortem proposes moving a check before a risky action, but no subsequent action was observed. Mark `proposed_correction`, not `demonstrated_repair`.

## Minimum useful recommendation

A useful future cue contains: `trigger; changed operation; consequential result or expected mechanism; failure/transfer boundary`. If it is only a generic admonition ("be more careful"), refine it or discard it.
