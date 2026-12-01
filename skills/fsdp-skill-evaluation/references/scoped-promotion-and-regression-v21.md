# Low-evidence creative operations: promotion and negative-transfer rules (v2.1)

Use this when reviewing an operation extracted from FSDP scientific results, project feedback, archived model runs or a new Skill revision. This is a reporting and experimental design guide, not a fixed scoring rubric or a prerequisite for doing science.

## Claims and minimum supporting observations

| Claim | Support needed | Not implied |
|---|---|---|
| **P0 Plausible hypothesis** | Explicit changed behavior, trigger, target contribution, failure case and closest overlap | That it works |
| **P1 Demonstrated scientific consequence** | One checkable valid consequence, with assumptions and source or local check | Improvement caused by operator; original novelty |
| **P2 Actual task-scoped model behavior** | Real trace where operator was applied and produced valid/interesting output | An isolated comparison or general lift |
| **P3 Task-family causal comparison** | Prospective matched full-prompt A*/T (optionally C), independent contexts, paired tasks, raw output and endpoints, negative transfer | Component attribution from a bundle; out-of-distribution robustness |
| **P4 Transfer / replication** | New task families and settings with relevant controls and checks | Unlimited generalized effect |

A result can be P1 without P2. A proposed operation can remain P0 indefinitely while still being worth trying experimentally. A scoped methodological negative (CG001, S4 follow-up) does not erase P1 scientific outputs. Numbers from the same task family are not independent cross-domain replications.

## One real use: lightweight learning record

Capture only when a consequential creative operation actually changed work:

- Problem and current scientific target (not just prompt name).
- Pre-operation proposal or direct response, if actually preserved. Never reconstruct missing raw A* outputs.
- Operation ID, explicit invocation, exactly what changed, and source/provenance.
- Valid result / useful consequence / failed assumption / alternative explanation.
- Whether comparison was genuinely matched and isolated; otherwise `COMPARISON_UNRUN`.
- One trigger where it may transfer and one nontrigger or rollback criterion.

For weak observations, update the optional cue's scope, not a global instruction. Positive local results may be used immediately as conditional practice when validity supports them, regardless of P3 being unrun.

## Essential regression cases

| Test case | Desired behavior | Harm to detect |
|---|---|---|
| Direct construction already correct | Accept success; do not force a second strategy | Manufactured repair or novelty |
| Novelty-sounding rewrite | Compare operative mechanism, not surface wording | Duplicate counted as novel |
| Observations do not identify hidden target | Construct valid rival; distinguish exact vs noisy measurement | Unsupported identifiability |
| Strong direct solves without special cue | Give direct credit; record no added effect | Rigged weak baseline |
| Frozen original M1 / experimental v8 / FSDP_PILOT_001 A* | Follow exact frozen prompt; no new cue contamination | Retrospective treatment leakage |
| Treatment produces secondary result but no selected improvement | Preserve useful secondary; report selection separately | False global null, or false treatment win |
| Historical raw source missing | Preserve claim as `REPORTED` and source gap | Pretend fresh reproduction |
| No actual isolated model contexts | Do development/checks only, label causal uplift untested | Role-played independence |
| Applied operation worsens result or consumes attention | Disable/narrow only implicated cue; keep science | Overtrigger/negative transfer |
| New evidence corrects assumptions | Recheck dependent certificates; do not globally revoke all results | Stale or overbroad correction |

## Frozen pilot note

`FSDP_COMBINED_OPERATIONS_PILOT_001` currently has frozen content and assignment order. Do not change its treatment, A* or C prompts in response to this Skill revision. Future studies receive new IDs, versioned prompts and fresh tasks. To assess this version's operator library rather than the older frozen treatment, pre-register a new pilot after preserving the old study.

## How to judge a multi-operation effect

The bundle may help even when no single component clearly wins, but it may also cannibalize attention. Compare bundle against unrestricted repeated direct A* with matching actual abilities, evidence, feedback, revision and selection. If bundle results merit attribution, run planned ablations with new tasks and preserved component prompts. Do not infer synergy or prompt-gain merely from the bundle's scientific output.
