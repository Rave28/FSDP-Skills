# Change and rollback capsule - illustrative fields

| Surface | Baseline available | Intended write | Protected? | Rollback source | Required observation |
|---|---|---|---|---|---|
| Local specification.md | Original bytes and hash | Revise terminology | No | Versioned local copy | Semantic anchor recheck, after authorized write |
| Connected native Docs | Revision ID unknown | Proposed synchronized update | No | `UNKNOWN` until host proves versioning | Actual host read-back; do not claim sync |
| Frozen experiment source | Immutable original | None | Yes | Not applicable | Confirm untouched scope |

`PLANNED` is not `CHANGED_OBSERVED`; a passed structural ZIP check is not proof that a native connection was updated. Irreversible external email cannot be rolled back by restoring a local text draft.
