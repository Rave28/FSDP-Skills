# Source notes and boundaries (2026-11-26)

The Skill is an independently authored synthesis; no external app code copied or executed. Read bibliographic records/abstracts and available publisher excerpts, not a systematic review or clinical/psychometric validation. The exact finite decision/battery theorem is elementary minimax and coding/covering mathematics adapted for this instructional setting; do not claim worldwide novelty.

- Tatsuoka (1983), Rule Space, DOI https://doi.org/10.1111/j.1745-3984.1983.tb00212.x ; ERIC https://eric.ed.gov/?id=EJ296184 . Motivates modeling competing erroneous operation rules instead of grading only right/wrong.
- Corbett & Anderson, Knowledge tracing, DOI https://doi.org/10.1007/BF01099821 . Publisher record lists 1994, print metadata can show 1995. Motivates separating evolving knowledge from observed performance. The bundled helper is not BKT and does not use fitted probabilities.
- Xu & Zhang (2016), Identifiability of Diagnostic Classification Models, DOI https://doi.org/10.1007/s11336-015-9471-z . Motivates checking whether a diagnostic model is identifiable; their statistical results do not establish the helper's deterministic assumptions.
- Chi et al. (1994), Eliciting Self-Explanations Improves Understanding, DOI https://doi.org/10.1016/0364-0213(94)90016-7 . Motivates appropriate self-explanation prompts and tests requiring inference, not universal prompting rules.
- VanLehn (2011), Relative Effectiveness of Human Tutoring, Intelligent Tutoring Systems, and Other Tutoring Systems, DOI https://doi.org/10.1080/00461520.2011.611369 . Motivates attention to answer-, step-, and substep-level interaction; no effect size exported to this Skill.
- Shute (2008), Focus on Formative Feedback, DOI https://doi.org/10.3102/0034654307313795 . Motivates specific feedback tied to the task, not the person, while allowing feedback timing/type to vary.
- Butler (2010), Repeated Testing Produces Superior Transfer of Learning Relative to Repeated Studying, DOI https://doi.org/10.1037/a0019902 ; PubMed https://pubmed.ncbi.nlm.nih.gov/20804289/ . Four experiments on repeated testing of prose and subsequent transfer, motivating fresh retrieval/transfer tasks. Do not infer universal transfer or durability from one answer.

Pinned Awesome AI Apps commit `147939c6022029d2ea3caf425f46539df034e372`. Inspected code excerpts in `memory_agents/study_coach_agent/`:
- `study_graph.py`, blob `6e46c2c9cdc0ebd707f8b56cdbc758963a4a2368`, 253 lines. Quiz/explanation generation around 63-112; evaluation around 115-174; graph entry generate_quiz then evaluate, lines 177-253. `run_full_evaluation` constructs fresh state with answers and no original quiz. Static path allows regenerated questions to be evaluated against previous responses. No observed runtime mismatch is claimed.
- `app.py`, blob `53650a3530fb09d22ac92c5ca538079294ef4cf0`, 483 lines. Initial quiz persisted in UI around 313-320; full evaluation called with answers and explanation around 354-360 without stored quiz. Session score and feedback displayed around 372-392. Exact item binding and aid exposure should be retained.
- `memory_utils.py`, blob `d8b7df5d7f068bf3bfe5ada16649d2f2a8a9d4b0`, 210 lines. Study session summary and progress retrieval around 114-161; a summary score is not a complete evidence record.

Use original source locators and local task evidence. Do not make source inspiration into an efficacy claim, or use these source observations as permission to change the upstream repository.
