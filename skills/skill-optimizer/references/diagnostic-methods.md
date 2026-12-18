# Host-aware diagnostic methods

## Host-specific sources and evidence boundaries

Only inspect authorized sources relevant to the requested task. Do not scan all accounts by default.

| Host | Possible evidence | Limit |
|---|---|---|
| ChatGPT Chat/Work | Exposed Skill entrypoint reads, actual tool results, user-provided trace or export, accessible uploaded/Project sources | No assumed full session logs, hidden dispatcher events, global memory, native Project history or other-account access. A read proves retrieval of the returned content, not automatic selection or subsequent application. |
| Claude Code | `~/.claude/skills/*/SKILL.md`, `~/.claude/projects/**/*.jsonl`, explicit Skill tool events where recorded | Check schema, coverage, success and version. Intent or an invocation attempt is not a successful retrieval. |
| Codex | `~/.codex/skills/*/SKILL.md`, `~/.codex/sessions/**/*.jsonl`, authorized session_meta/base_instructions, response_item, event_msg, turn_context | Context inclusion and workflow markers are exposure and possible application clues, not proof of a dispatcher decision. Do not assume a particular historical schema remains supported. |
| Shared local installation | `~/.agents/skills/*/SKILL.md` or actual host-declared paths | Same-name copies may differ. Read available originals; do not declare an active owner without loader evidence. |

A user-supplied export can establish only what it contains. Label statements, observed events, missing coverage and inferred semantic judgments separately. Record the relevant event window and task IDs, source identity and whether original bytes/text were opened. If access is missing, continue a static or incident-limited diagnosis without fabrication.

## Partial observation example

For a fixed known set of N genuinely required, available opportunities, partition into S observed selected, M observed not selected (coverage established), U unknown; N=S+M+U. Full-sample undertrigger rate belongs to [M/N, (M+U)/N]. Selection rate belongs to [S/N, (S+U)/N]. If N=0 or the actual opportunity set is unknown, the full rate is N/A; do not extrapolate. Known-subset rate M/(S+M) is descriptive only and not unbiased without a missingness assumption. Keep different events (selection vs read) separate and never use the bounds to prove the cause of a miss. If applicability itself is uncertain, stratify unresolved opportunities or report bounds only for the known applicable set. Do not assign hypothetical unknown events a favorable or unfavorable score.

Example: S=4, M=2, U=6, N=12. The same record permits worlds with 2 or 8 misses; [2/12,8/12] is the sharp bound. Calling six missing events actual failures is not justified. A rare capability can be correct and useful even with zero observed opportunities; undertrigger cannot be assessed then.

## Static quality checklist

Use actual host specification/validator where available. The original heuristic inventory remains useful as a set of inspection questions, not universally mandatory pass/fail criteria.

1. Parse YAML frontmatter using a real parser; check supported fields and identity naming rules.
2. Check description length and explicit triggers, nontriggers, primary intent and discoverability.
3. Flag unclear or redundant workflow detail in descriptions, but preserve useful discriminators.
4. Check scope/overview/rules clarity; heading names are not required unless host contract says so.
5. Examine directive density and contradictions; emphasis alone is not compliance evidence.
6. Check body size, narrative clutter, semantic coherence, duplicated or missing operations.
7. Validate quoting by parsing, not naive colon/string matching.
8. Inspect critical information position, primary intent near the beginning, and complexity of trigger conditions.
9. Verify referenced files, scripts, tool requirements and on-demand details against the actual host.
10. For description/body size, directive density, early-position and trigger-count heuristics, preserve historical reference points (1024 characters, first 250 characters, 500 words, 500 lines, first 20%, more than 5 capitalized directives per 100 words, two trigger conditions) as prompts to inspect, never proof of failure. Apply exact constraints only if the current platform contract supports them.

## Legacy report compatibility

Legacy Skill Optimizer offered a 1-5 composite with weights trigger rate 25%, reaction 20%, completion 15%, static quality 15%, undertrigger 15%, token economics 10%; overtrigger, conflicts and environment were qualitative. Preserve the original report as historical evidence. The old instructions did not specify reproducible conversion from every metric to a 1-5 component score and redistributed missing weights. Do not silently recreate or renormalize it. If a user explicitly requests a compatible composite, require a defined, fixed component mapping and complete comparable behavioral evidence; otherwise return N/A or explicitly named static/subset diagnostics. Report the denominator, version, host and mapping. Do not present an arbitrary aggregate as scientific usefulness, independent outcome or comparison evidence.

## Source leads from the original Skill

These are the original Skill's cited research leads, not newly verified findings in this revision. Consult relevant primary versions before attributing specific effects or applying numerical thresholds: Memento-Skills (arXiv:2603.18743); MCP description quality (arXiv:2602.18914); Liu et al., Lost in the Middle (TACL 2024); He et al. (arXiv:2411.10541); IFEval (arXiv:2311.07911); Meincke et al. (2025, incomplete original bibliographic locator). Prior research about one host or experiment is not a measurement of this library. No numerical effect size is assumed.


## Freshness and decision-relative repair

Use on a material change or repeated failure, not as a compulsory audit after every update. Bind the current authoritative rule or tool contract, affected actually consumed Skill version, the earlier premise and its new observed value, and the acceptance requirement. Test whether the changed premise affects the specific operation. A successful output under a changed version is not proof of identical behavior; a missing route marker is not proof of nonselection. When visibility itself was explicitly required, a missing visible record can establish an output-contract issue even while selection/application remains unknown. Keep these findings separate so the repair addresses the first evidenced deficiency.

**Finite decision example.** A required procedure is reported invisible after a host update. Where compatible with the actual record, let the possible diagnoses be outdated installed entrypoint, correct entrypoint with missing trace, or genuine routing failure. Consider permitted read-only next operations: inspect the actual entrypoint/loader identity, inspect trace coverage, or run an authorized matched routing probe. For illustration, suppose the admissible useful next-operation sets are respectively {identity, probe}, {coverage, identity}, {probe, identity}. Their common action is identity inspection; execute or recommend it if available, without resolving all diagnoses first. A result may eliminate alternatives or leave the exact diagnosis open. In a different example with sets {identity, probe}, {probe, coverage}, {identity, coverage}, every pair intersects but the common intersection is empty. No universal next operation follows from that pairwise fact. Recover a discriminating observation or report conditional recommendations, respecting actual scope, capabilities and jointly compatible states. Do not infer these sets from a convenient answer.

Apply decision-relative retention: preserve original observations and a verified unaffected property only if its support and receiving requirements remain applicable; do not reuse an old exact-version receipt as current evidence. Choose the smallest sufficient corrective proposal: no change where current behavior already meets the requirement, task clarification for a one-off, reference/case addition for a specific reusable lesson, output-contract repair for a demonstrated reporting deficiency, metadata/routing correction for an evidenced selection defect, or procedural correction for stale assumptions. Escalate to a new owner or Skill only for a distinct missing capability. Specify one adverse regression and one ordinary case that should remain unaffected where material; no automatic mutation or fabricated model test.

This adapts portable COC-COM (common adequate action over jointly compatible states) and COC-RET (property support distinct from exact identity) to freshness diagnosis. The source operations are documented in Adaptive Reasoning Resource Manager's knowledge reference, not a source of project authority. Preserve the distinction between observed events, diagnosed drift and candidate correction.
