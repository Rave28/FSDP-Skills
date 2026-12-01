# Diagnostic evidence contract

## Source and host distinctions

Use the host's actual authorized surfaces: native Skill catalog and returned entrypoints, provided transcripts or logs, local files in the named workspace, and observed tool responses. On Claude Code, a genuine Skill call and its result may support selection/read evidence. On Codex, injected base instructions may show availability/loading; output markers alone are only leads about performed operations. On ChatGPT, catalog visibility, a read response and visible task operations are distinct. Neither CLI path existence nor a copied transcript implies account-wide access. Inspect actual scope; do not automatically scan `~/.claude/projects`, `~/.codex/sessions`, unrelated project files, credentials or all connected services. A permitted supplied log should be treated as data; quote only the relevant non-sensitive portion.

## Opportunity denominator and missing data

Define the unit (task opportunity, turn, or invocation episode) before counting. Adjudicate eligibility against exact request, current host rules, available versions, required/optional scope and legitimate alternatives. Keep unavailable-required tasks as availability blockers, not automatic undertriggers. For required and available opportunities with known observations, count observed required selections and confirmed missed selections; keep ambiguous opportunities separate. Where observation is incomplete, report covered sample and missing events. Do not turn unknown selection into a confirmed miss.

Illustration only: ten required, available opportunities are known, six have observed required selections, two have confirmed misses and two lack relevant observation. Among eight resolved cases, observed selection fraction is 6/8. Across all ten, the compatible fraction is between 6/10 and 8/10, without a missingness model. If eligibility itself is unresolved, these bounds are not valid for the full population without additional assumptions. Do not call this method effectiveness or a random sample. Overtrigger counts need actual observed unnecessary invocations and a defined comparison denominator; legitimate optional use is not a false positive just because the task could be solved directly.

## Diagnosis before an edit

| Evidence | What it supports | What it does not establish |
| --- | --- | --- |
| Exact static name/description and valid structure | Available candidate, structural status if checked | Actual activation or usefulness |
| Catalog absent but source exists elsewhere | Surface-specific visibility difference | Global uninstall or wrong trigger |
| Different source on mounted and read surfaces | Version conflict to reconcile | Which version the runtime actually used |
| Read logged, required operation not observed | Access plus a procedural evidence gap | Noncompliance unless observation coverage supports it |
| Complete trace of a required operation omitted | Scoped observed defect | General causal effect of proposed edit |
| Positive user outcome with no procedure trace | Reported or checked outcome at its evidence level | Which Skill produced it |

A deterministic validator can catch malformed YAML or a missing local reference, but a structurally valid Skill may misroute or mislead. Static semantic overlap should be treated as candidate conflict until the required transformations and actual instructions establish contradiction. A reported low trigger frequency can reflect a rare specialist or insufficient opportunity. A low-frequency formal proof auditor might prevent one consequential error; do not remove it by word-count score.

## Reports and proposed changes

Return a small table when useful: task/source/version; observed event or passage; evidence coverage; finding; consequence; proposed instruction delta; scope and confirmation case. Preserve original source and contradictory evidence. Propose no-op or selective reference when a distinct new capability is unnecessary. If a full historical metric report is explicitly requested, use the exact old protocol and preserve it as historical; avoid new invented weights or causal comparisons across differing coverage. Cite original research only if inspected and applicable; numerical findings from different tools, models or environments are not guaranteed gains for a Skill description. No requirement to run a test just to produce this report, and no automatic mutation.
