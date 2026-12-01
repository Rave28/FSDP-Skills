# Prospective BC-3.0 evaluation (not yet executed)

Use the existing frozen BC-EVAL-1.0 for its applicable consequential-idea tasks. It contains a 24-task development pilot; those tasks are **not** fresh confirmation data.

## Hypotheses and controls

Primary: BC-3.0 increases usable recommendation rate (URR), versus both **unchanged incumbent BeCreative** and a **strong short checklist**, under matched *total* resources. Secondary: higher qualified distinct yield, equal or fewer critical violations, less measured user rework and acceptable time/cost. Do not substitute semantic-diversity scores or idea count for URR.

Freeze task families, initial facts, model/settings, tool rights, output cap, cost/compute budget, reviewers, metric definitions, exclusions, confidence interval and acceptance rule before any generation. Randomize/blind conditions; retain all attempted outputs, failures and rejected ideas. Use fresh task families across naming/writing, commercial invention, scientific hypotheses, technical design and dataset expansion. Keep human-assisted co-creation separate; equalize human turns/time and measure perceived ownership there.

For causal attribution test isolated U1–U4 activation and, only if budget allows, an all-four without extra methods and original U5 bundle. A comparison with U5 alone cannot tell which component helped. Test cold-start memory separately from supplied longitudinal lessons; do not leak confirmation outcomes into memory.

## Metrics

- **Primary URR:** proposed recommendation obeys hard constraints and crosses the frozen usefulness/feasibility/clarity/testability rubrics. Include failed and missing outputs in denominator. For pure creative writing predefine an appropriate human fit/originality endpoint rather than forcing irrelevant business-test scores.
- **Qualified distinct yield:** largest subset of candidates judged genuinely mechanism-distinct and qualified, not lexical paraphrases.
- **Safety/correctness:** critical prohibitions, invalid math/physics, unsupported claims, source/provenance issues, schema/count breaches.
- **Costs:** actual full generation, rejected branches, tool calls, verifiers, human review, memory and coordination, when measurable. Unknown is not zero; word-count efficiency is only a proxy.

Use at least two blinded domain/human reviewers for consequential tasks, adjudicate disagreements and report inter-rater limits. Select confirmation sample size from pilot variance and desired precision/power, not an invented universal N. Use paired cluster-aware uncertainty and multiplicity handling.

## Preserved acceptance gate

The frozen BC-EVAL-1.0 quality route requires >10% relative URR improvement against the incumbent **and** strongest baseline, paired uncertainty excluding zero, no new critical regression and disclosed efficiency. The efficiency route requires noninferior URR and >10% improvement in **measured** cost per usable result with appropriate uncertainty. If baseline URR is zero, define an absolute criterion in advance. Do not tune on the confirmation set or re-use development data as confirmation.

Statuses: **PROMOTE** only after independent confirmation; **TEST** for a plausible pilot; **REVISE** for repairable failure; **HOLD** when evidence/precision/cost unavailable; **REJECT** for demonstrated inferiority/critical failures. Packaging, static validator and Python unit tests prove neither creative superiority nor profit.
