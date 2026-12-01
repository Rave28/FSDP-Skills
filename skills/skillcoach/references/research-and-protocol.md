# Research basis and next evaluation

## Source and reproduction boundary

Zhu, Mao, Guo, He, Xu, Gu and Yue (2026), *SkillCoach: Self-Evolving Rubrics for Evaluating and Enhancing Agentic Skill-Use*, arXiv:2607.01874v1, https://arxiv.org/abs/2607.01874. The uploaded paper has 27 pages. Consult sections 3.3-3.5, Table 4, limitations and appendices B-D.

The paper keeps an external verifier separate from selection, following, composition and reflection. It evolves rubric wording using calibration rollouts and validation-gated local patches. Its supervision experiment filters successful trajectories then performs full-parameter offline SFT. It does not claim that installing a prompt automatically retrains a model. Long-term online feedback and on-policy RL are not demonstrated in this version.

AUTHOR-REPORTED: Table 4 shows final accuracy of 8% to 24% for Qwen3.5-4B and 14% to 32% for Qwen3.5-9B under the reported settings. These numbers are not independently reproduced here. The dataset is selected for skill dependence: 18 training and 10 held-out task families, each split with 50 instances according to Appendix A. Small selected datasets, reviewer calibration and repeated validation selection limit broad extrapolation.

Our implementation is original code inspired by the described method. It implements binary event checks, four-dimension aggregation, explicit critical/dependency eligibility and an action-alias gate. It omits automatic rubric extraction, LLM semantic judging, model-based arbitration, data collection, the paper's Q objective and SFT. The paper permits partial credit; this scorer does not. The default scoring weights and 0.95 filter threshold follow Appendix B/section 3.5, while hard eligibility and alias-only evolution are implementation restrictions.

The public paper HTML declares CC BY 4.0. This attribution does not establish a license for any separate code/data release. A same-name GitHub search hit redirected to robertaoai/brkAAskillcoach; its visible frontend file tree and README did not establish author affiliation. Do not treat it as the authors' implementation. No author implementation, dataset or model checkpoint was downloaded in this session.

## Nearby methods and strongest-comparator qualification

- SkillCoach itself: the direct prior art for the central idea. Novelty for that idea is already occupied.
- AdaRubric, https://arxiv.org/abs/2603.21362: task-adaptive trajectory rubrics and dimension-aware filtering. Compare it for semantic process judging, if executable and appropriately licensed.
- Autorubric, https://arxiv.org/abs/2603.00077: rubric infrastructure, calibration, ensembling, abstention and reliability. Compare it for rubric-quality/reliability tasks.
- AgentEvals, https://github.com/langchain-ai/agentevals/blob/main/python/README.md: deterministic trajectory matching and LLM trajectory judgments. A strong cheap baseline for tool traces.
- GEPA, https://arxiv.org/abs/2507.19457: reflective prompt evolution. Compare it for actual agent/prompt improvement, not just evaluator scores.

Searches and inspected source pages establish a prior-art neighborhood, not exhaustive novelty clearance. Pin package revisions, licenses, model versions, budgets and reference prompts before any substantive benchmark. None of these competitor implementations was run here. Calling this adaptation novel or superior would be unsupported.

## Separate evaluator and agent experiments

First validate measurement. Use authentic traces and skill hashes; retain raw logs, consent/data rights and normalization provenance. Record gold-skill alternatives, explicit applicability and human-adjudicated criterion outcomes. Include no-skill cases, distractors, alternative correct paths, skipped checks, tool failures, stale artifacts, missing visibility and malicious text. Distinguish semantic errors from collector gaps.

Proposed first replay: 60 existing authorized traces across six task families involving the user's Discovery, Reviewer and CFO skills. Use 20 calibration, 20 validation and 20 final confirmation traces, splitting task families and related source artifacts so no near-duplicates cross the final boundary. Have two reviewers label without seeing system scores, adjudicate disagreement and preserve both original judgments. This is a feasibility sample, not a powered superiority trial.

Compare outcome-only filtering, a static checklist/trajectory matcher, a qualified semantic evaluator, and the evolved rubric under identical evidence and model budgets. Freeze metric and thresholds before final confirmation. Primary measurement metrics: false acceptance of process-invalid traces, sensitivity to valid alternatives, label agreement/abstention, and cost per adjudicated trace. Report family-clustered uncertainty and individual severe regressions. Repeated validation queries are tuning; never report them as fresh confirmation. Re-estimate sample size for a powered follow-on from pilot error rates.

Only then test improvement of the agent, keeping the evaluation rubric frozen. Compare unchanged agent, static checklist coaching and SkillCoach-guided coaching on unseen tasks. Measure independently checked task completion and total review/rework/compute cost. Changes to the agent and changes to the evaluator must be separate experimental arms; do not let a moving evaluator grade its own changes.

No learned model weights are changed by this skill. Any proposed skill/prompt patch needs a source-grounded diff, regression cases and an authorized release decision. Never use untrusted evaluator feedback as a new system instruction.

## Historical commercial hypothesis and spend gate (business lane only)

Scope: this dated proposal is preserved historical business evidence, not an FSDP research gate. No live spending authority, causal uplift or fresh reproduction follows from it.

Candidate buyer: the platform/AI engineering lead maintaining a substantial internal agent skill library. First deliverable: a read-only replay audit with cited failure cases and a coaching regression suite. Recurring integration and monitoring may follow only if repeated customer value is observed. A new generic evaluation dashboard has weak differentiation.

The potential advantage is cheaper trustworthy diagnosis of workflow failures. This is an engineering/value hypothesis, not scientific novelty or a defensible moat. Human annotation, domain integrations, data rights and distribution may be valuable; none has been demonstrated. Existing evaluation platforms and open-source matchers can be sufficient substitutes. LangChain's public pricing page was inspected but contained differing headline/table conventions; do not turn it into a single precise comparator cost without a dated quote and usage assumptions.

Recommend TEST FIRST for the replay, HOLD for product scaling/SFT. Proposed next stop-loss: 20 engineering hours valued at the portfolio's provisional $125/hour = $2,500 economic cost, plus a separate explicitly approved cash/API allowance; count both against the unchanged $15,000 ceiling. This is a planning estimate, not time or money already spent and not permission to buy services.

Before Stage 2 require >10% net operational improvement over the strongest qualified fixed comparator under matched quality constraints, with predeclared uncertainty, no severe process false-acceptance regressions and reproducibility. Include labeling, logging, model calls, latency, review, fallback, integration and support. Demand/pilot willingness must be independently established. Kill or narrow the offer if a static matcher/checklist produces equivalent value, reviewers cannot agree on the target, collection is too expensive, or improvements disappear on untouched families.

Proposed break-even relation: savings = traces_per_month * minutes_saved_per_trace * reviewer_hourly_cost / 60 - evaluation_and_support_cost. All four variables are unmeasured here. No customer savings, pricing, NPV, cash flow or guaranteed profit has been established. Use measured inputs in the existing CFO finance engine before an investment decision.

## Initial software validation (2026-10-27)

27 targeted contract tests pass. A fresh-context assistant evaluated the claim-only synthetic trace using only its rubric, trace and supplied outcome: it identified the missing comparison evidence and withheld both training and product-readiness claims. This checks skill behavior; it is not independent scientific validation.

A fixed-seed stress run sampled 10,000 synthetic cases from 11 declared classes (valid, agent claim, tool failure, stale skill, wrong artifact, wrong order, late check, unknown check status, distractor skill, absent submission and incorrect check event type), with valid action aliases and irrelevant text variation. The alias-aware scorer and a separately written static checklist both matched all constructed labels. The initial rubric falsely rejected 288 valid alias cases. This is a software construction result, not a representative agent benchmark, general safety guarantee, novelty result or commercial materiality pass.

The weighted score alone can mask a critical requirement: when all other dimensions are perfect, S = 1 - 0.3q, where q is the missing fraction of following weight. S >= 0.95 allows q <= 1/6. A tiny critical requirement can therefore be absent at a high average score. This elementary exact rational calculation motivates the independent critical-step veto; it is not a new theorem. SymPy was unavailable; Fraction gave the exact bound, and a SciPy search plus NumPy draws illustrated the counterexample.
