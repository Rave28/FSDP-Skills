# Evaluation and unchanged acceptance standard

## Freeze and compare

Use the bundled [BC-EVAL-1.0](bc-eval-1.0.json), an exact copy of the user's frozen standard, for update comparisons. Do not change its thresholds, labels, old results or application rule to make an update pass. It is a project operational standard, not a universal scientific metric.

Freeze incumbent/candidate versions, tasks/families, constraints, available model/version/settings, tools, output/compute budgets, rubric, exclusions, minimum practical gain and stopping rule before confirmation. Compare the previous skill, strongest simple checklist and candidate. Isolate one change when attributing a cause. Count all attempts, failed outputs, selection/reviewer calls and revision overhead; compare feedback with an equal-budget retry.

Keep calibration, development, selection and untouched confirmation separate by task family. Old executed tasks are development/regression data. Avoid paraphrase/translation leakage and keep labels unavailable during generation/tuning. Do not use a successful example or a fresh-context exercise as evidence of general advantage.

## Outcomes, efficiency and calibration

URR is usable selected recommendations divided by all assigned tasks; include missing/invalid outcomes as failures. Apply the frozen task-local gates: both blind reviewers must pass usefulness >=3, feasibility >=3, clarity >=2, constraints, test quality >=3 when applicable and no critical breach. Do not impose a test-design gate on ordinary writing that only requests a finished artifact. Freeze applicable gates before evaluation, never after seeing outcomes.

Retain conservative qualified distinct yield, critical failures by type/severity, recommendation quality, test quality, words and observed elapsed time. Distinguish valid distinct ideas (fluency), covered mechanisms (flexibility) and selected-result usefulness. More diversity does not imply a better recommendation.

Measure actual total cost per usable result, latency and human correction time when available. Include optimisation/setup overhead, tool calls, retries, failed runs, selection and review. Use null/unavailable for unknown costs. Words are only a reading-burden proxy, not measured human time or billing tokens. If no output is usable, cost per usable result is undefined; report the failure instead of a finite or zero value.

Use task-local anchors; missing evidence is unassessed:

| Dimension | Weak | Promising | Supported |
|---|---|---|---|
| Usefulness | Poor fit/no identified need | Clear need, plausible benefit | Observed improvement on the actual task |
| Mechanism distinction | Rename/paraphrase | Different operation/premise | Difference survives named prior-art comparison |
| Feasibility | Violates constraints | Plausible but untested dependencies | Required checks work within stated limits |
| Clarity | Operation obscured | Understandable operation/assumptions | Reproducible specification/criterion |
| Testability | No falsifier | Defined comparison/pass rule | Decisive check executed and recorded |

Record hard gates before preference weights. Do not score away invalidity. Do not assume a “9/10” means the same thing across tasks/domains or judges. Inspect domain-level outcomes and compare with human ratings before pooling. Judge confidence and rubric compliance are not outcome truth. For probabilistic forecasts use verified outcomes and proper scoring rules separately.

Prefer blinded matched comparisons with randomized order and independently informed reviewers, with disagreement/abstention handling. Register primary comparisons and multiple-testing corrections. Report counts, paired uncertainty and clustering at the actual independent family/runner unit; do not bootstrap dependent synthetic rows as independent. Same-model roles remain correlated.

## Confirmed improvement gate

Preserve the exact resource for details:

- Quality route: >10% relative URR improvement versus frozen incumbent and strongest baseline; paired interval excludes zero; no new critical regression; efficiency disclosed.
- Efficiency route: lower paired 95% URR difference bound above -0.05, >10% improvement in independently measured total cost per usable result with uncertainty excluding zero, and no new critical regression.
- Before a confirmed usability claim: untouched fresh task families and blinded human/domain-expert assessment. If evidence is missing or the acceptance condition is not met, report INCONCLUSIVE.
- For zero baseline URR, relative gain is undefined; preregister an absolute criterion in a new protocol before running confirmation.

User authorization permits deploying a candidate without implying that it passed this gate. BC-2.0 is such an authorized, unconfirmed revision. Do not tell the user it is proven better.

## Local pilot and checks, 2026-10-27

The old skill produced 17/24 usable recommendations (70.8%), the checklist 20/24 (83.3%), and plain prompting 14/24 (58.3%). Old-skill minus checklist was -12.5 percentage points, with paired block-bootstrap 95% interval approximately [-29.3, +8.3]. No reliable superiority was established. Six blocks, no within-cell replication, AI judges, correlated tooling and no measured provider cost/human review time limit the findings.

Both reviewers flagged one old-skill creative answer's proposed anonymous response totals as violating a no-data-collection rule. Inspection of the answer reproduces that literal requirement conflict. This supports checking constraints across test plans/metrics; it does not establish that BC-2.0 fixes all such failures.

The prior 31 corpus-helper tests, 10,000 fixed-seed lineage cases and two initial fresh-context exercises check limited structural/instruction behavior. They do not establish creative-quality or downstream-training gains. Schema validity, lexical diversity and corpus size do not prove label truth, independence or downstream lift.

BC-2.0 deployment checks: skill-format validation, internal-link/metadata checks, byte-identical frozen-standard verification and all 31 existing corpus tests passed. Two fresh-context exercises returned a single French slogan within six words and five workshop mechanisms with a compliant proposed desk check under a no-data-collection restriction. These are limited instruction/constraint checks, not a matched comparison, human usefulness judgement or confirmation that the revision passes the improvement gate.

The frozen original protocol/results stay historical. Refer to user-approved artifacts for raw traces; do not copy old task answers into future confirmation prompts.

## Process versus outcome

Assess selection, following, composition and reflection from actual outputs, sources, tool records and files. Keep process adherence separate from usefulness and economics. Protect critical gates and frozen labels; do not auto-edit SkillCoach or other skills. Test rubric revisions on fixed adversarial and fresh traces only under separate authorization.

Treat field feedback through feedback.md. A reported preference can immediately guide the user's next answer, while causal/performance claims still need controlled evidence.
