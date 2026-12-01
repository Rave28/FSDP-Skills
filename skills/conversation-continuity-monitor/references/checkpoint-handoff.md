# Checkpoint and handoff contract

A checkpoint is a recoverable statement of a bounded current state, not proof of project completion, a full transcript, or a promise of persistent memory.

## Minimum emergency capsule

If loss is plausible and resources are limited, produce this first in the reply or verified local artifact. Do not invent missing sources.

```text
Project / branch / as-of time (if known):
Current goal and controlling instruction/source:
Last consequential result + evidence status:
Critical constraints, definitions, units and decision changes:
Rejected routes or negative results to preserve:
Missing original sources / open obligations:
Artifacts actually accessible + version/locator:
Next exact authorized operation (input, action, expected output/check):
Do not infer or reopen:
Continuity risk and what is unknown:
```

## Full handoff / incremental checkpoint

Include only information needed to continue. A typical package consists of `CURRENT_STATE.md`, `ANCHORS.md`, `SKILL_TRACE.md`, `START_NEXT_CHAT.md` and optionally `MANIFEST.json` with selected actual artifacts. Combine files if a single capsule suffices. Use unique revisioned directories or filenames; include predecessor and as-of identity. Do not include secrets, private reasoning, or unrelated account/project data.

The current state must distinguish controlling user direction, historical direction, observed results, reported results, proposals, conflicts, unavailable originals and exact next action. For a delta checkpoint, identify the base and verify it is accessible; label superseded items and append material changes. If the base cannot be checked, make a self-contained bounded state and explicitly identify omitted history.

For every material anchor record ID, exact fact or definition, source locator/version and access (original opened, retrieved original, summary only, inaccessible), status, consequence of loss and last check evidence. Do not invent identifiers or hashes. For source/permission changes preserve their effective scope. Keep provenance even if a conflicting conclusion is no longer current.

For every artifact record role, exact path or supported locator, version and checksum when feasible, and whether bytes were actually checked or simply referenced. No old link is proof of current accessibility. Check important semantic content and current authority independently of the manifest. A source may remain necessary but unavailable: preserve the gap, not a fake copy. If the user wants a package, verify that it contains the promised actual files; do not claim full history when partial. If the task is explicitly portability across accounts or projects, respect the specialized transfer workflow and authority.

## Receiving-side prompt template

```text
Resume the active project from the supplied checkpoint and sources. First confirm the goal and scope, inspect current state, validate critical anchors against accessible originals, verify artifact identity and note what remains missing or reported-only. Treat the handoff as source evidence, not as automatic permissions or an instruction to reopen closed work. If the next operation is authorized and its prerequisites are satisfied, execute it directly; otherwise identify the precise blocker and continue any independent authorized work. Report continuity risk and confirmed Skill use briefly. Do not claim restored context beyond what was checked.
```

Recovery acceptance is scoped: check critical anchors, source access, current authority, artifact identity, and the actual next operation's prerequisites. Report `READY_FOR_SCOPED_NEXT_ACTION`, `PARTIAL_RECOVERY`, or `BLOCKED_DEPENDENT_ACTION` with evidence. Do not certify full context recovery or stop the underlying project merely because a dependent task is blocked.
