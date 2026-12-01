# Destination-admission procedure

Load when a receiving account/project is about to rely on a transported packet. It is a suggested procedure, not a cross-account connector, automatic import or policy override.

1. Verify which packet bytes/files are actually present and readable in the receiver's *current* environment. Do not infer a local sandbox path from the origin's download link.
2. Read `START_HERE` and only the relevant manifest/claim entries. Mark source locators that cannot be reached from the destination `SOURCE_UNAVAILABLE`, not silently verified.
3. Inspect current destination Skill catalog and entrypoint for any candidate change. `skill.zip` in a reference archive is not installed. Do not downgrade current newer Skills based solely on an older export.
4. Recheck current project goals, status, permissions, constraints and allowed actions. If the destination has no authoritative current source, hold that assertion and preserve the origin's historical report separately. Revoked, project-scoped or source-account approvals do not become destination grants.
5. Classify portable items as `ACCEPT_AS_REFERENCE`, `VERIFY_SOURCE`, `HOLD_CONFLICT`, `EXCLUDE` or `REQUEST_SCOPE`. State the smallest specific missing source/permission when action is blocked.
6. Resume only an admissible next action through actual available tools. For research, distinguish copied valid results from a new independent result. Keep protected studies sealed; do not open private tests merely to reconcile the transfer.

## Case contrasts

- `ZIP hash matches` -> copied packet intact; not scientific proof or live repository state.
- `Source Drive URL exists` -> locator recorded; not destination access.
- `Skill description matches` -> possible functional overlap; not identical versions or successful routing.
- `Last origin note says DONE` -> historical asserted state; not destination `VERIFIED_DONE` without required evidence.
- `User said transfer my research` -> may create a local sanitized package; not permission to send messages, install Skills, or share secrets with a third party.
