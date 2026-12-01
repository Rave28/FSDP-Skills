# Dynamic cumulative Skill reconciliation roadmap (RM1)

**Purpose:** maximize valid, useful, original, generative and transferable functions across the actual Skill library, not its size, file count or audit count. Preserve the user's installed snapshot, historical positive and negative results, and independently useful later functions. Adopt GitHub as the maintained development source after individual reconciliation, not as evidence of native installation or model efficacy. This is an execution schedule, not permission to execute a protected study or a background automation.

## Owner scope amendment — 2026-12-01

Exclude RaSeen/AEGIS, FET, WTD, 3LM, SERAG and REFLEX project Skills. [Scope register](../provenance/reconciliation/RM1_OWNER_SCOPE_EXCLUSIONS_20261201.json). Preserve original inventory 255 and schedule 57 for history; 48 rows and nine W07 batches now excluded, leaving 207 effective names and 48 batches. W03D effective owners are reviewer and source provenance only; W06D1 retains general sensing/metrology but excludes water-network-sensor-research. WTD/SERAG mappings are conservative; preserve all earlier results and admitted bytes without counting excluded work. No further excluded-owner reconciliation, dedicated testing or adoption. Baseline sections below are historical.

## Observed starting point

- Main: `45e4602943b6a48f030e0d1277573aacae212775`; exact tree `f9ba2f003b196a312da76708ab050fdcadf1b011`.
- W01: four complete owners admitted by [PR #1](https://github.com/Rave28/FSDP-Skills/pull/1). [PR CI](https://github.com/Rave28/FSDP-Skills/actions/runs/46548346889) and [main CI](https://github.com/Rave28/FSDP-Skills/actions/runs/46548445295) observed successful. Prior local evidence: 195 Skill contract tests and 13 repository tests, not 208 model trials.
- Baseline: 241 backup entrypoints (228 direct, 13 nested) + five seed-only candidates + four historical aliases + five separately named experimental variants = 255 names. This is a bounded workfront, not all installed Skills or all account history. Of 255, four merged, 235 review pending, 16 special (four aliases, five platform-managed, two protected-resource holds, five experimental holds). Within the 235, 190 normal, 34 project-scoped, 11 legacy review. The baseline denominator stays stable; new names are separately admitted with a new revision, not silently added to a completed count.
- [INPUTS.json](../provenance/reconciliation/INPUTS.json) pins the exact owner-supplied archives and seed. [HISTORICAL_SOURCE_LEADS.json](../provenance/reconciliation/HISTORICAL_SOURCE_LEADS.json) contains 91 separate historical source records. They are evidence leads, not 91 extra install targets. Source vault and raw/protected materials remain offline.

## State authority and artifacts

| File | Role |
|---|---|
| `provenance/reconciliation/WORKFRONT.csv` | One row per name; sole current workfront disposition and evidence link. Keep original source hashes and candidate counts. |
| `provenance/reconciliation/BATCH_SCHEDULE.json` | Machine-readable 57-batch schedule, advisory order, hard gates, purpose and acceptance. Batch membership is in WORKFRONT, not a second status ledger. |
| `catalog/library.json` and `skills/` | Actual admitted repository trees and file hashes; not installed-state evidence. |
| `provenance/reconciliation/<owner>.json` | Source/version and operation-level decisions, tests, adverse cases, unresolved gaps, rollback. |
| `tasks/plan.md` | Next execution contract and per-owner completion criteria. |
| `tasks/todo.md` | Human-readable RM1 schedule snapshot derived from WORKFRONT; do not use it to override current status. |
| Git history and PR/CI | Reviewable changes and actual observations, including revisions of the plan. |

Use the current workfront and catalog when resuming, not the age of this document or an assistant report. No standalone second roadmap state store.

## Main phases and baseline scope

| Phase | Purpose | Names | Route |
|---|---|---:|---|
| W00 | Resolve historical aliases | 4 | Review when the canonical owner is touched |
| W01 | Source mining, feedback, context retrieval, SkillCoach | 4 | Merged and CI observed successful |
| W02 | Context, goal, capability and execution intelligence | 36 | 35 ordinary reviews, 1 protected hold |
| W03 | Creative and scientific discovery | 29 | 23 ordinary reviews, 6 protected/experimental holds |
| W04 | Software engineering and automation | 23 | Ordinary reconciliation |
| W05 | Applications, learning, writing, services and delivery | 34 | 29 ordinary, 5 host review-only |
| W06 | Domain science, mathematics and technical reasoning | 80 | Individual specialist review |
| W07 | RaSeen, REFLEX and FET project overlays | 45 | 34 scoped active/project reviews, 11 legacy reviews |
| W08 | Cross-owner closure and useful adoption | 0 additional | Synthesis of baseline dispositions; no extra owner or mandatory experiment |

## Rolling execution schedule

The 57 entries below include W01, three hold batches, two legacy review batches and the alias/host review batches. One batch is a planning window, not a fixed day, model call, quota or forced combined commit. For each actual execution window, complete one complex owner or a small genuinely coupled subset; keep independent results mergeable and continue other ready work. Split a deep mathematical or source-recovery task instead of weakening the acceptance rule. Do not estimate calendar duration without actual capacity and source-access evidence.

Default ordering respects the declared advisory edges at RM1; the scheduler can promote independent work if a preferred predecessor is blocked or an exact admitted consumer result is sufficient. All normal work is source/authority gated per owner; the only initial named hard batch prerequisite is the already satisfied W01 foundation. A scientific integration requires any actually consumed upstream result to be valid, not all members of its named earlier batch to be complete. Holds never block unrelated work.

| Rank | Batch | Focus | Names | Mode | Preferred earlier batch(es) |
|---:|---|---|---:|---|---|---|
| 1 | `W01` | Source and learning foundation | 4 | COMPLETED | - |
| 2 | `W02A` | Context, goals and cumulative execution | 5 | NORMAL | W01 |
| 3 | `W02B` | Capabilities, action contracts and safe cooperation | 6 | NORMAL | W02A |
| 4 | `W02C` | Source, claim and state reconciliation | 6 | NORMAL | W02A |
| 5 | `W03A` | Creativity-first scientific inquiry | 5 | NORMAL | W02A |
| 6 | `W03B` | Target, representation and mechanism discovery | 5 | NORMAL | W02A, W03A |
| 7 | `W06A` | Five seed-only mathematical foundations | 5 | NORMAL | W03B |
| 8 | `W02D` | Preservation, verification and change impact | 6 | NORMAL | W02A, W02C |
| 9 | `W05A` | Learning, language and visual explanation | 5 | NORMAL | W02D, W03A |
| 10 | `W03C` | Generative scientific concepts and idea development | 5 | NORMAL | W03B |
| 11 | `W02E` | Adaptive reasoning effort and progression | 5 | NORMAL | W02A |
| 12 | `W02F` | Routing, semantic handoffs and reusable outcomes | 7 | NORMAL | W02A, W02C, W02D |
| 13 | `W04A` | Software intent, sources and assumptions | 5 | NORMAL | W02B, W02D |
| 14 | `W03D` | Scientific review, provenance and semantic transfer | 4 | NORMAL | W02C, W03B |
| 15 | `W03E` | Method evaluation and experimental governance | 4 | NORMAL | W02F, W03A |
| 16 | `W05E` | Research applications and durable deliverables | 5 | NORMAL | W02D, W03B |
| 17 | `W05B` | Human services, institutions and logistics | 6 | NORMAL | W02B, W02D |
| 18 | `W06D1` | Sensing, metrology and water networks | 4 | NORMAL | W03B, W05E |
| 19 | `W06C1` | Causal and statistical design | 4 | NORMAL | W03D, W03E |
| 20 | `W02H` | Protected adaptive-orchestration resources | 1 | HOLD_PROTECTED | W02B, W02F |
| 21 | `W04B` | Implementation and regression engineering | 5 | NORMAL | W04A |
| 22 | `W04E` | Data, interfaces and recurring operations | 4 | NORMAL | W02D, W04B |
| 23 | `W04C` | Security, CI and production lifecycle | 5 | NORMAL | W04A, W04B |
| 24 | `W04D` | Performance, frontend and browser verification | 4 | NORMAL | W04B, W04C |
| 25 | `W05C` | Business discovery and communication | 5 | NORMAL | W02C, W03C |
| 26 | `W05D1` | Narrative, scene and spatial sound | 4 | NORMAL | W05A |
| 27 | `W05D2` | Language and cultural interpretation | 4 | NORMAL | W05A |
| 28 | `W06B1` | Algebraic, proof and formal semantics | 5 | NORMAL | W03D, W06A |
| 29 | `W06B2` | Algorithmic, numerical and optimization certificates | 4 | NORMAL | W06A, W06B1 |
| 30 | `W06C2` | Probabilistic inference and calibrated evidence | 3 | NORMAL | W06C1 |
| 31 | `W06D2` | Optical, astronomical and multimodal observations | 3 | NORMAL | W06D1 |
| 32 | `W06E1` | Dynamical systems and control | 4 | NORMAL | W06B2 |
| 33 | `W06E2` | Reduced, coupled and asymptotic models | 4 | NORMAL | W06E1 |
| 34 | `W06I` | Ecological and biological systems | 4 | NORMAL | W06D1, W06E2 |
| 35 | `W06F1` | Continuum, electrical, energy and material mechanisms | 5 | NORMAL | W06B2, W06E2 |
| 36 | `W06F2` | Constructive physical and spatial design | 5 | NORMAL | W06B2, W06F1 |
| 37 | `W06G1` | Joint feasibility, transport and network operations | 4 | NORMAL | W06B2 |
| 38 | `W06G2` | Operational process and financial flows | 3 | NORMAL | W04E, W06G1 |
| 39 | `W06H` | Classical, quantum and distributed information | 5 | NORMAL | W06A, W06B2 |
| 40 | `W06J1` | Experimental and dataset architecture | 4 | NORMAL | W03E, W06C1 |
| 41 | `W06J2` | Source admission and qualitative inquiry | 4 | NORMAL | W02B, W02C |
| 42 | `W06K` | Strategic, economic and argument structures | 4 | NORMAL | W06B2 |
| 43 | `W06L1` | Coherent forecasts and reverse scenarios | 3 | NORMAL | W06C2, W06E2 |
| 44 | `W06L2` | Stochastic paths and reliability | 3 | NORMAL | W06E2, W06L1 |
| 45 | `W07A` | RaSeen strategy and communication owners | 6 | PROJECT_SCOPED | W02F, W05A, W05C |
| 46 | `W07B` | RaSeen research and quarantine | 4 | PROJECT_SCOPED | W07A, W03D, W06J1 |
| 47 | `W07C` | RaSeen governed coding and handoff | 5 | PROJECT_SCOPED | W07A, W04C |
| 48 | `W07D` | RaSeen audit and release boundary | 6 | PROJECT_SCOPED | W07C, W07B |
| 49 | `W07E` | RaSeen continuity, performance and Skill routing | 5 | PROJECT_SCOPED | W07C, W07D |
| 50 | `W07G` | REFLEX scientific and provenance overlays | 3 | PROJECT_SCOPED | W02C, W06E2, W06G2, W06J2 |
| 51 | `W07H` | FET engineering and continuity overlays | 5 | PROJECT_SCOPED | W02D, W06G1 |
| 52 | `W07F1` | RaSeen legacy enforcement and truth roles | 5 | LEGACY_REVIEW | W07D, W07E |
| 53 | `W07F2` | RaSeen legacy coordination and packaging roles | 6 | LEGACY_REVIEW | W07D, W07E |
| 54 | `W05H` | Platform-managed capabilities | 5 | HOST_REVIEW | W05A, W05E |
| 55 | `W00A` | Historical transfer aliases | 4 | ALIAS_REVIEW | - |
| 56 | `W03H1` | Protected FSDP gate resources | 1 | HOLD_PROTECTED | W03E |
| 57 | `W03H2` | Named BeCreative experimental variants | 5 | EXPERIMENT_HOLD | W03E |

The exact names and within-batch proposed order are in `tasks/todo.md` and `WORKFRONT.csv`. The batch-specific output and validation conditions are in `BATCH_SCHEDULE.json`. Priority bands are not scores: P0 is the initial enabling/blocker focus, P1 known useful recovery or high-reuse value, P2 other specialist work; HOLD and DONE are never treated as ready ordinary tasks. The default rank is the initial cross-phase sequence. A source-supported event can override it, with the reason recorded. No weighting by scientific financial cost, ROI or token use.

## One-owner execution and evidence contract

1. **Bind**: read the exact current owner from GitHub if admitted; compare backup, relevant mounted and reader revisions, seed and historical trees. Bind actual source IDs, archive/member paths and digests. Do not infer installation from any of them. Identify complete/partial/denied sources and protected exclusions. Do not repeat an unchanged denial.
2. **Recover meaning**: inventory consequential historical operations, corrections and adverse outcomes. For each, record retained/subsumed, restored, improved, superseded (with reason), inapplicable or unresolved. Distinguish a new useful functional operation from a new name, file or wording. Check what the owner consumes and produces; keep independent legitimate owners and direct reasoning.
3. **Choose and build**: KEEP, ENHANCE, REFERENCE, MERGE, NEW only for a distinct function, or HOLD. Preserve unrelated files and newer independently useful behavior. A KEEP can be a good result if evidence shows no useful change. Use optional references and deterministic helpers where they address real failure. Correct false or stale procedures; do not copy private records or protected checkers to the public/synthetic development surface. Never retire/replace a legacy or host-managed Skill just because its name resembles another.
4. **Verify**: check structure/resource closure and relevant public/synthetic tests; use exact proof/counterexample or targeted application where necessary. Test trigger/nontrigger and negative boundary when changed. For changed shared contracts, exercise the affected producer-consumer pair; do not rerun all historical experiments. A local test is not proof of model uplift. Missing evidence is an explicit scoped limitation.
5. **Integrate**: update the individual provenance, catalog (only admitted owners), WORKFRONT row and changelog in a branch from current main. Preserve source/rollback identity. Run `python -B tools/library.py check`, repository regressions and selected safe Skill suites; review the diff, exact tree and CI. Merge only the verified candidate with current head checks. Independent completed owner results may merge even when siblings are held. Do not bulk import the old seed.
6. **Use/adopt separately**: build the exact reviewed single-owner package when useful; compare actual native version and resource reader before replacing. Only supported authorized native action or explicit manual import. Record installed/read/observed-use status separately. Never block other source reconciliation on absent installation API or unmeasured causal advantage. If a real deployment task specifically requires installation, leave that task open until actual observed native admission.

### Terminal disposition versus evidence

Normal rows transition from REVIEW_PENDING to IN_PROGRESS, then RECONCILED_MERGED (actual checked repo merge), KEEP_VERIFIED (no new revision needed, record exact admitted/retained source), REFERENCE_ONLY, SCOPED_DEFERRED, or BLOCKED with reason. The existing special statuses remain until a lawful condition changes: HISTORICAL_ALIAS_REVIEW, HOST_MANAGED_REVIEW_ONLY, HOLD_PROTECTED_RESOURCE, HOLD_EXPERIMENT_VARIANT. Record reviewed alias/legacy/host outcomes as explicit disposition with evidence. An unresolved hold is not a completed functional Skill; a documented disposition can close the baseline inventory without claiming full function recovery. Preserve earlier facts when reopening affected work; never overwrite the reason for a negative result.

## Dynamic scheduling and change control

At each consequential re-entry, read actual current head and relevant current row(s). Check whether the intended operation still advances the original library goal. Choose among ready work using: (a) scope and actual source/tool/authority gates, (b) observed functional regression or consequential dependency, (c) scientific/application value, novelty potential and reuse, (d) meaningful independent work when a source is blocked. Use default rank as a tie-breaker, not an automatic mandatory order. Balance specialist and cross-cutting work; after W02A a distinct scientific/application batch may advance before completing all W02. Correct direct work should not be displaced by a control-layer repair without a real need.

| Actual change | Scheduling response |
|---|---|
| New exact source or a previously inaccessible archive becomes available | Rebind only affected owners, inspect actual missing operations, promote when it changes the result. |
| Verified regression or lost functionality | Move affected owner and actual consumers to P0; preserve unaffected work; repair or revert exact offending delta. |
| New owner correction or changed project goal | Reassess scope and task priority; retain independent findings and protected exclusions. |
| Useful research result or newly discovered reusable mechanism | Route to the appropriate existing owner; make a concrete proof/prototype/test where needed, not a forced new Skill. |
| Tool/access failure or unavailable premise | Record exact blocker and re-entry condition, switch to an independent ready owner. Do not repeatedly retry or substitute a synthetic result for real evidence. |
| Conflict with an independently newer installed revision | Compare operations and preserve both where compatible; hold ambiguous replacement. |
| Shared contract or source changes | Revalidate actual affected consumers and keep unaffected results. New hard dependency needs a named consumed property and reason. |
| Local/remote verification mismatch or uncertain mutation | Inspect actual branch/ref and exact tree before retry; retain prior validated revision. |

A material replan changes the affected rows and batch rank/preference/dependency only, with dated evidence, reason, preserved obligations and next action in the PR/per-owner record. Keep stable IDs and original scope. No automatic polling or background worker. If a blocked high-priority owner becomes ready, compare its value to the current active result; finish a small independently useful slice or checkpoint before switching. No forced rotation. Parallel work is permitted only with actual independent contexts and no conflicting shared files/permissions; serialize final catalog/workfront changes on current main, rebase/revalidate if necessary. Do not fabricate concurrent agents.

## Historical source queue (91 records, separate from owner count)

Use the actual recommendation labels in HISTORICAL_SOURCE_LEADS as navigation, not authority or proof of usefulness:

| Historical label | Count | Current scheduling rule |
|---|---:|---|
| EXTRACT_EXISTING | 14 | Read relevant original; compare exact operation with current owner; preserve only distinct useful contribution. |
| ADAPT_ONLY | 25 | Check provenance/license, scope, assumptions and transfer function before authoring a bounded adaptation. |
| ON_DEMAND_TOOL | 26 | Use as optional tool/resource inspiration when task requires it, not automatic Skill creation. |
| CANDIDATE_TEST | 11 | Build discriminating public/synthetic case when it changes a real decision; do not claim causal benefit. |
| DEFER_OFF_MISSION | 11 | Keep a reasoned source lead; reopen only on real demand or changed mission. |
| EXACT_DUPLICATE | 4 | Preserve locators and byte identity, not duplicate operation or experiment count. |

For sources missing original bytes, preserve exact locator and access status; use an available original or clearly bounded text excerpt only when sufficient. Do not treat an old source summary as the missing original. Link useful admitted source findings in each owner record, not entire archived conversations. 91 source records, 705 historical atlas trees and 255 workfront names are distinct denominators; no total-account completeness implied.

## Protected, platform and project boundaries

W00 aliases are assigned to their canonical W03A/B/E owner when it is reviewed; do not wait for a final global alias pass. W02H and W03H1 are explicit resource-closure holds, with exact safe dependency separation required before admission. W03H2 preserves U1-U5 named experimental variants separately; no normal adoption, tuning or execution, and original 00-04, M1/FSDP-META-001, frozen v8 and their answers/checkers remain protected. W05H reviews actual platform contracts without replacing docx/pdfs/slides/spreadsheets/skill-creator. W07 active project overlays require their current applicable law; legacy owners remain explicit opt-in/reference until a supported disposition. No cross-project operational mutation, private conversation transfer, publication or spending from this roadmap.

## W08 checkpoint and continuation

When the baseline review reaches stable dispositions, verify coverage of all 255 rows, exact merged owner sources and unresolved holds. Review only meaningful owner collisions and shared consumer contracts; use fresh relevant public/synthetic cases to evaluate actual functionality, not an arbitrary benchmark quota. Record retained/improved capabilities, known unsupported functions, source gaps and native adoption separately. Close the initial inventory with explicit evidence rather than claiming every Skill fully restored; preserve the open development backlog. Additional source-derived research or new capability requests become subsequent revisions, not a new compulsory audit. General model-benefit claims require their own fair prospective comparison, not W08's structural tests.

## Next exact operation (not executed by this planning change)

`W02A_CONTEXT_GOAL_AND_EXECUTION_RECONCILIATION`. Begin with the five owners and the exact sources in `tasks/plan.md`. Recover and compare their applicable current and historical functions, commit each independent verified owner, and exercise the actual cross-owner continuity/workfront contract when enough owners are reconciled. No full-library reimport and no new mandatory method experiment. At RM1 the next action is planned, not performed.
