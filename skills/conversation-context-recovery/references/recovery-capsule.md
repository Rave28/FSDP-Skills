# Optional portable recovery capsule

Use the project's existing handoff format first. A complex emergency recovery can use the following compact structure; not mandatory for a focused lookup.

- `CURRENT_STATE.md`: current goal, actual supported status, governing constraints, working definitions, important surviving results, material failures/corrections, active branches and why the current direction was chosen. Distinguish report from actual recheck.
- `SOURCE_MAP.md`: source IDs, locator/version/hash when available, scope/coverage, inspected spans, omitted or inaccessible sources. Original exports remain unmodified.
- `EVIDENCE_AND_ARTIFACTS.md`: material claim/decision -> precise source span or artifact reference -> evidence level -> current applicability. For files: original mention, expected identity, candidates, actual byte verification or missing status. Keep conflicts and unknowns.
- `NEXT_ACTION.md`: task, prerequisite inputs, exact transformation/check, expected deliverable, hard exclusions, scope of permission and what unlocks a blocker. Continue immediately if requested and possible.
- `ROADMAP_VIEW.md`: optional compact visual progress view for a substantial project; derive from same records, not a separate truth store. Use checked within scope, source-reported, needs recheck, blocked, planned, and next. A reported completion is not verified. Show pending and excluded branches; use counts only for a known bounded set of milestones, never percentages of cognition or full restoration.

For user-visible recovery, the concise equivalent can be:

**Recovered context:** what is established, current direction and why.
**Evidence/limits:** exact anchors, files actually accessible, what is historical or unresolved.
**Progress:** meaningful checkpoints only, with source-supported states.
**Next action:** execute when requested and feasible; otherwise identify the indispensable input and continue independent work.

Do not package the whole private transcript/index by default. If the user explicitly wants a handoff, provide verified local files with a manifest and a short start prompt. Make clear which originals must accompany it. Avoid duplicate stores, blanket certainty, or claims of restored account settings or hidden model state.
