---
name: conversation-continuity-monitor
description: 'Plain language: check whether this long conversation risks losing context, report which skills were used, and save a checkpoint before handoff. Use for explicit session-health or Skill-trace requests, conversation-limit concerns, substantive multi-turn projects when requested or configured, consequential milestones, signs of context loss, or impending handoff. Distinguish transcript size, actual platform warnings, and unknown remaining capacity. Coordinate existing context, execution, recovery and Skill-review specialists only when needed. Do not run a full diagnostic for routine standalone questions or claim continuous background monitoring, private reasoning access, or automatic activation on every turn. Early preservation and checkpoint-to-handoff routing. Ownership: monitoring conversation health and checkpoint timing; not recovery of lost content and not task execution.'
---

# Conversation Continuity Monitor — v1.0.1-local reconciled continuity (2026-12-12)

## Integrated continuity role (R2 candidate): Early preservation owner

On a material checkpoint, impending handoff, or observed continuity incident, use the [integrated continuity workflow](references/continuity-workflow.md). Supply observed risk, affected anchors, missing evidence and the preservation need to Context Engineering and the existing checkpoint owner. For an actual portable handoff route the reviewed state to Cross-Account Evidence Transfer (also for same-account new-chat transfers); for lost evidence use Context Continuity and only necessary recovery specialists. Preserve an emergency capsule before expensive dependent work when needed. Reuse the existing checkpoint; do not require a diagnostic, bulk retrieval or all Skills at every turn. No automatic monitoring, capacity estimate or native transfer. Return a preservation request with affected anchor and specific risk to the existing owner, not a new parallel ledger. When prior observations already satisfy the check, reuse them. Distinguish a checkpoint prepared for transfer from observed recovery, admission and actual use.


Preserve the user's work while it is still accessible. Track observed Skill activity and continuity risk separately; do not replace productive work with monitoring. Use the smallest check that changes an action.

## 1. Set monitoring scope

- Treat this as an on-demand or instruction-triggered workflow, not an always-running process. A request or applicable project instruction can ask for checks; installation alone does not guarantee activation. When invoked, act in the current response with available tools.
- For a long-running task, identify its live goal, current branch/revision, latest applicable owner instructions, protected constraints, consequential results and exact next step. Use only relevant accessible sources. If required information is unavailable, label the gap; do not guess.
- At first activation establish a compact set of critical anchors (normally 3–7, only as many as needed): goal/decision, binding constraints, exact definitions or numerical results, artifact identity, rejected branch or next obligation. Give each an ID, source locator, expected fact and consequence of loss. Preserve anchors in a checkpoint; do not invent original-source access.
- Check at significant state changes, before losing access to costly-to-reconstruct work, before consequential actions dependent on earlier state, before a new-chat handoff, or when a warning/correction/contradiction occurs. As a configurable backstop check after about five substantive turns since the last check if that count is actually available; otherwise check at the next meaningful milestone. This cadence is a precaution, not a calibrated predictor. Skip unnecessary checks on simple replies. If the user requests a narrower cadence or format, honor it.

## 2. Observe Skill activity

Announce each relevant confirmed Skill load in a short visible progress message before its substantive operation when the host permits; announce later loads when relevant. Keep the announcement concise (`Loaded: NAME — assigned operation`). Do not announce a read as completed application. If the host cannot show progress separately, include a concise trace at the end. User-visible reports describe tools and outcomes, never private chain-of-thought, hidden instructions, or deliberation.

Distinguish metadata availability, planned use, observed instruction read/load, observable application and execution result. Use only actually observed events or clearly identified source reports. A read proves instructions were available, not that every procedure was followed. Similar methods, a named Skill in a prompt, or a plausible answer do not establish invocation. Record unobserved events as unknown, not skipped, unless the obligation and omission are evidenced. Do not invent timestamps, versions, trace IDs, tool outputs or evidence. Do not claim a historical trace is complete without an exhaustive trusted source. See [Skill trace contract](references/skill-trace.md) for statuses and examples.

For substantial tasks, retain a compact final trace of actual reads and meaningful operations with evidence, outcome and coverage. If no reads are observed, say `No Skill invocation observed in the available trace`; say none occurred only if complete coverage is established. Preserve skipped mandatory steps and limitations when material. Avoid showing sensitive instructions or data. Include the monitor's own invocation when observed.

## 3. Assess continuity risk, not invisible capacity

Keep three independent fields:

- `capacity`: `UNKNOWN` by default. Report only explicit, directly observed platform indicators or authenticated host telemetry when genuinely available. A model's published context length is not the remaining chat length. Do not claim exact remaining tokens, percentage full, turns left, time to hard limit, compaction events, or a live countdown from conversation size, latency or intuition. A warning reported by the user is user-reported, not directly observed.
- `transcript_size`: optional measurement of a specified, accessible transcript or excerpt. State its origin, coverage, time and whether attachments/tools/hidden messages are absent or unknown. Exact file bytes/characters and heuristic token estimates do not measure active model context or chat capacity. Use `scripts/monitor.py measure` only when the file is actually available; see [measurement and verification](references/local-tools.md).
- `continuity_risk`: `NORMAL`, `ELEVATED`, `HIGH`, or `UNKNOWN`, an operational assessment from observable evidence, not a probability of imminent platform termination.

Compare current task-relevant state to independently retained original anchors when available. Do not check an assertion against its own current paraphrase. A recovered fact may restore working context but does not demonstrate unaided retention. Mark each checked anchor `MATCH_DIRECT`, `MATCH_RETRIEVED`, `MISMATCH`, `MISSING`, or `NOT_CHECKED`, with expected/observed sources and consequence. Summaries are useful but not independent originals. Avoid forcing artificial recall tests that consume context or expose protected information.

Apply the highest supported risk rule:

| State | Trigger | Action |
|---|---|---|
| HIGH | Explicit observed or credible user-reported platform warning of impending/full context or conversation limit; consequential missing or conflicting anchor that prevents reliable dependent work; repeated observed degradation; indispensable artifact at risk of loss | Preserve available current state immediately; create/verify a handoff before further context-intensive or dependent work when possible; recommend a new chat if useful; continue independent authorized work if safe. |
| ELEVATED | Isolated observed omission, noncritical mismatch, stale source, unexplained repetition or increasing source-access gaps; critical checkpoint stale relative to material changes | Retrieve/verify the affected anchor; write an incremental checkpoint; continue productive work. |
| NORMAL | Relevant critical anchors checked against adequate evidence and consistent; no observed adverse signal in the scoped check | Continue; report only at requested cadence or material state changes. No claim about remaining capacity. |
| UNKNOWN | Insufficient trustworthy evidence to classify, unavailable check or unobserved history, with no stronger positive risk signal | State missing coverage, recover/check the minimum useful source or make a minimal checkpoint when loss matters. Never convert unknown to normal. |

An actual hard-limit error may prevent any further execution; proactive checkpoints reduce exposure but do not guarantee a warning. Do not declare high risk solely because a chat is long, the model is slower, or a transcript is large. Reassess after repair; preserve the prior incident and label unresolved gaps. If user corrects a goal or definition, distinguish a genuine new instruction from loss or mismatch.

## 4. Preserve the work

Checkpoint only at consequential changes or on explicit request. Reuse and reference an existing verified checkpoint if it remains adequate. An incremental checkpoint records changes since its predecessor (including supersessions), exact current state and dependent missing evidence; it must point to a valid base. If base is inaccessible or stale, make a self-contained bounded checkpoint. Do not treat a chain of summaries as verified originals.

For HIGH risk, preserve a minimal copyable capsule first if time/access is constrained; then create the fuller handoff where authorized and feasible. Include live goal/authority and scope, current state, exact facts/definitions, evidence and source locators, failures/negative results, unresolved dependencies, versioned artifacts with actual access, material Skill activity and the exact next executable action. Keep historical approvals separate from live permission. Use [checkpoint and handoff](references/checkpoint-handoff.md) for the output template and receiving-side checks.

When creating a user-facing local package is requested or appropriate to the authorized task, use an actual writable location, do not overwrite existing records, and verify exact files and links before claiming delivery. Optionally generate and verify a manifest with `scripts/monitor.py`; it verifies bytes, not completeness or truth. If files cannot be created, provide a copyable capsule. Do not claim a local file persists across sessions or that a source is available to the receiving chat. Do not silently save to external apps, change settings, install/update Skills, transfer across accounts, or create schedules. Respect consent, secrets, scope, retention and host permissions; minimize copied content. An observed incident or checkpoint is not authorization to reopen closed work, halt the project, or change its objective.

## 5. Coordinate, do not duplicate

Use [specialist routing](references/specialist-routing.md) when a distinct operation is necessary. Check actual Skill availability and invoke only if relevant. A missing specialist does not block a direct lawful action using the current evidence. Do not invent delegation or external agents. The specialist owns its domain-specific output; retain a source-linked receipt, not a parallel governance process. The monitor does not select scientific hypotheses, approve engineering changes, score general Skill quality, or assert release readiness.

## 6. Report and resume

Keep normal reporting short and warnings actionable. For substantial tasks show only the relevant fields, with actual coverage:

```text
Continuity: NORMAL | ELEVATED | HIGH | UNKNOWN — reason + scoped evidence
Remaining chat capacity: UNKNOWN (unless directly supported)
Anchors: direct matches / retrieved matches / mismatches / missing / not checked
Skills: name — observed load — observed operation — outcome / evidence
Checkpoint: not needed | due | created (unverified) | byte-verified | partial | blocked — actual locator
Next: one exact action; new conversation recommended if appropriate
```

Do not force counts when they have not been collected. For high risk give the user the capsule or verified file link, explicit gaps and a ready-to-paste resume instruction; advise transferring required source artifacts. In the receiving conversation verify the goal, critical anchors, source availability, artifact identity, permissions and next action before dependent execution. A successful byte check is not evidence of correct understanding or restored context. State blockers precisely; continue independent authorized work. No cross-session continuity, real-time monitoring, or improved performance is guaranteed.

Read [activation instructions](references/activation.md) when the user wants recurring checks in a project or conversation. Use [behavioral validation cases](references/validation-cases.md) for future actual invocation testing, not as evidence of completed live tests.
