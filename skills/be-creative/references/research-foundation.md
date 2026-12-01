# Research foundation

Read optimization-evidence.md for the 2025–2026 optimisation literature and its adoption boundaries; read parameters.md for the operational defaults. BC-2.0 is a user-authorized deployment of research-informed procedures, not an experimentally confirmed improvement. Preserve the frozen BC-EVAL-1.0 resource and distinguish local pilot measurements from user-reported field feedback.

## Attribution and version boundaries

- Zhang et al., *Verbalized Sampling: How to Mitigate Mode Collapse and Unlock LLM Diversity*, https://arxiv.org/abs/2510.01171 . Initial submission 2025-10-01; abstract metadata revised to v4 on 2026-07-15. Inspected v3 full text (2025-10-10) at https://arxiv.org/html/2510.01171v3 for prompts/results; v4 full-text retrieval failed during development. Do not conflate versions.
- Ruan et al., *Evaluating LLMs' Divergent Thinking Capabilities for Scientific Idea Generation with Minimal Context*, https://arxiv.org/abs/2412.17596v4 , 2026-02-23. Inspected supplied PDF and official abstract.
- Domergue et al., *The divergence dynamic: How unconventional thinkers may give agentic AI an edge*, Deloitte Insights, 2025-12-08, supplied PDF. Its opening grid story is explicitly hypothetical. Team-design discussion is practitioner perspective, not controlled evidence of agent performance gains.
- Zhu et al., *SkillCoach: Self-Evolving Rubrics for Evaluating and Enhancing Agentic Skill-Use*, https://arxiv.org/abs/2607.01874v1 , 2026-07-02, supplied PDF. Adapt selection/following/composition/reflection versus external outcome; do not claim its training results reproduced.
- Supplied skills: `creative-thinking-for-research` and `autogpt-agents` (Orchestra Research), `brainstorming-research-ideas`, `brainstorming` (claude-domain-skills), pasted BeCreative (author not supplied). Treat as procedural inspiration; installation snippets and broad efficacy claims were not independently validated. No framework/provider dependency is inherited.

## Findings versus design choices

VS requests multiple responses with verbalized probabilities. In inspected v3 experiments, creative-writing diversity improved 1.6–2.1 times versus direct prompting. The 25.7% figure is a human-evaluation comparison, not universal quality. A synthetic-math experiment reports 30.6% for the direct-data baseline versus 37.5% for VS-Multi, a 6.9 percentage-point difference under those conditions. These results were not reproduced here.

Numbers depend on model, task and variant. VS-Standard exists alongside variants using additional reasoning or turns; universal dependence on “extended thinking” is not established. Verbalized estimates are not calibrated likelihoods. Selected-answer quality is different from set diversity; factual-task accuracy does not follow from diversity.

LiveIdeaBench judges originality, feasibility, clarity, fluency and flexibility under its own definitions and model-panel procedure. BeCreative's mechanism-coverage rubric is an adaptation, not a replication of its flexibility formula/leaderboard. A model originality score is not prior-art verification or a proof.

Hard gates, lineage auditing, bounded evolution and Dry-Lab handoffs are engineering choices informed by prior project failures: repeated mechanisms, weak baselines, shifted objectives, missing evidence and hypothetical economics. Their prospective benefit remains unmeasured. Source dates, accessed versions and retrieval gaps must remain explicit when updating claims.
