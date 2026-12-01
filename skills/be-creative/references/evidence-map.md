# Evidence map: externally reported effects vs. BC-3.0

Reviewed 2026-10-27. Sources are primary papers or author/project summaries. All effects are **author-reported**, not reproduced here. No item demonstrates combined BC-3.0 superiority.

| Lever | Reported result and primary source | Allowed inference |
|---|---|---|
| Verbalized Sampling | Zhang et al., https://arxiv.org/abs/2510.01171: 1.6–2.1× greater creative-writing diversity than direct prompts in reported settings | Conditional diversity strategy. Not selected-option validity, calibrated likelihood or universal uplift. |
| Research idea generation | Si et al., ICLR 2025, https://proceedings.iclr.cc/paper_files/paper/2025/hash/ea94957d81b1c1caf87ef5319fa6b467-Abstract-Conference.html: >100 NLP researchers, AI ideas judged more novel but slightly less feasible; model self-evaluation/deduplication remained problematic | Separate novelty, feasibility, correctness and reviewer confirmation. |
| Question-led co-creation | Maier et al., CHI 2026, https://doi.org/10.1145/3772318.3791185: N=486 main and N=640 follow-up; question-led collaboration improved quality while preserving diversity/ownership; simple suggestions did not perform equally | Offer question-mode only for human-led sessions. U5 positive-options.md needed this correction. |
| Delayed model exposure | Qin et al., CHI 2025, https://arxiv.org/abs/2502.06197: 60 writers; beginning with AI reduced independent original ideas and ownership | Optional independent human seed, not an autonomous model mechanism. |
| Individual vs. population | Meincke et al., *Nature Human Behaviour* 2025, https://www.nature.com/articles/s41562-025-02173-x: individual creative ratings improved while idea-pool diversity fell; PNAS Nexus 2026 https://doi.org/10.1093/pnasnexus/pgag042: model outputs more homogeneous than human crowd | Count genuinely distinct qualified mechanisms; do not optimize the best rating alone. |
| Semantic divergence | Bellemare-Pepin et al., *Scientific Reports* 2026, https://www.nature.com/articles/s41598-025-25157-3: linguistic etymology strategy and sampling temperature changed divergent-association scores in studied models; 100,000-human comparator | Conditional linguistic technique if task fits; temperature only if tool exposes it. |
| Analogical forcing | Liu et al., 2026 preprint https://arxiv.org/abs/2603.19087: random cross-domain mapping helped humans; no statistically significant average LLM originality gain | Require a mathematical or functional bridge, use direct-user-need control. |
| Formatting cost | Yun et al., Findings EMNLP 2025, https://aclanthology.org/2025.findings-emnlp.836/: format structure suppressed open-ended output diversity under studied settings | Use compact intermediate notes where feasible, preserve required final schema. |
| Persona contamination | de Araujo et al., EMNLP 2025, https://aclanthology.org/2025.emnlp-main.1364/: expert roles often positive or nonsignificant; irrelevant attributes caused regressions approaching 30pp | No automatic persona/MBTI framing. |
| Fictitious rewards | Belotti et al., 2026, https://belerico.github.io/artificial-effort/: 23 LLMs, 8 tasks, verbally offered money had no observed effect | No fictional prize default. Different task domains require new tests. |
| Ungrounded self-revision | Huang et al., ICLR 2024, https://arxiv.org/abs/2310.01798: some intrinsic self-correction degraded reasoning without external feedback | Do not assume ungrounded self-revision helps. This does not prohibit constructive extension of a correct result or development from positive feedback. |
| Prompt evolution | Agrawal et al., GEPA ICLR 2026, https://proceedings.iclr.cc/paper_files/paper/2026/hash/0e9e708b6f48e14fd0ac29e167413f76-Abstract-Conference.html: six-task avg +6pp vs GRPO and up to 35× fewer rollouts; ACE https://arxiv.org/abs/2510.04618 reports task-specific +10.6% agent/+8.6% finance | Prompt optimization may work with logged feedback, budget, baseline and holdout; **not** demonstrated creativity gain. |
| Real agent communication | Park et al., 2026 preprint, https://arxiv.org/abs/2609.21032: communication helped with adequate compute/checkable progress, not always at tight budgets | Conditional authorization for true agents; named mental roles are not independent model trials. |

## Causal inference rule

An externally measured intervention result supports a hypothesis about that intervention in that study population, model and task. A translation to BeCreative is an **adaptation**. Adding interventions together does not add their percentage gains, can produce negative interactions and requires a new controlled test. Fixed candidate counts, one repair, branch limits and the mechanism ledger are engineering defaults, not published best settings.

## Productive negative evidence

The persona, reward and forced analogy results are reasons to **turn off unsupported defaults**, not to stop innovation. Strong creative discovery combines (a) a meaningful new mechanism, (b) a way it could fail and, when appropriate, (c) an informative derivation or discriminating experiment. Incomplete or long-horizon ideas remain eligible for exploration. The evidence supports selecting experiments that could change a decision, not automatically celebrating broad variation.
