# Evidence and provenance ledger — research sweep, 2026-11-21

This is a **selective, not exhaustive**, source-grounded review. Sources were discovered through web and academic searches and compared against original publisher/standards/repository pages where possible. A search result is not evidence of methodological validity. Links are references, not imported code or license to reproduce copyrighted material. Evidence strength is scoped **to what the original work examined**, not to this skill's effectiveness. This skill has no completed causal A/B efficacy evaluation.

## Scientific studies and models

| ID | Source and year | Supported insight and incorporation | Boundary / evidence type |
|---|---|---|---|
| R01 | [Flower & Hayes, *A Cognitive Process Theory of Writing* (1981)](https://eric.ed.gov/?id=EJ256235) | Writing involves interacting cognitive processes; separate planning, translating, reviewing | Theoretical model; no direct LLM skill effect |
| R02 | [Bereiter & Scardamalia, *Two explicative models for processes of written composition* (1992)](https://journals.sagepub.com/doi/abs/10.1080/02103702.1992.10822332) | Knowledge-telling vs knowledge-transforming; identify thought gaps instead of polishing them | Cognitive/educational account; not tested on GPT-6 |
| R03 | [Graham & Perin, meta-analysis of adolescent writing instruction (2007)](https://eric.ed.gov/?id=EJ772018) | Strategy instruction and goal-setting can help writing instruction; use explicit writing goals in coaching | Population grades 4–12; cannot transfer measured effect sizes to LLM output |
| R04 | [Gopen & Swan, *The Science of Scientific Writing* (1990)](https://john.regehr.org/reading_list/science.html) | Reader expectations: topic/context, important new information, verb and coherence | Scholarly rhetorical advice; not a universal grammar algorithm |
| R05 | [Toulmin argument primer, Purdue OWL](https://owl.purdue.edu/owl/general_writing/academic_writing/historical_perspectives_on_argumentation/toulmin_argument.html) | Identify claims, grounds, warrants, counterclaims and qualifiers | Pedagogical framework, optional for arguments |
| R06 | [Mann & Thompson, Rhetorical Structure Theory (1988)](https://www.degruyter.com/document/doi/10.1515/text.1.1988.8.3.243/html) | Coherence depends on relations between parts, not connector-word quantity | Descriptive discourse framework; not a fixed rewrite recipe |
| R07 | [Hyland, stance and engagement in academic discourse (2005)](https://journals.sagepub.com/doi/10.1177/1461445605050365) | Scientific and disciplinary voice signals qualification and reader positioning | Corpus of 240 published research articles; varies by discipline |
| R08 | [EditEval, CoNLL (2024)](https://aclanthology.org/2024.conll-1.7/) | Evaluate editing separately for clarity, fluency, cohesion, paraphrase, updates and source grounding | English benchmark; metric rankings do not automatically transfer to Arabic/French |
| R09 | [Evaluating Text Style Transfer Evaluation, NAACL Student Workshop (2025)](https://aclanthology.org/2025.naacl-srw.41/) | Separate style control, semantic preservation and fluency; human judgment remains relevant | Studied sentiment/detox across English/Hindi/Bengali; not a general human-writing test |
| R10 | [WritingBench, NeurIPS (2025)](https://proceedings.neurips.cc/paper_files/paper/2025/hash/4aedf0cba303537fcb6cf948bb41b2df-Abstract-Datasets_and_Benchmarks_Track.html) | Use diverse domains and task-specific evaluation criteria, not one universal style score | Benchmark includes LLM-generated/materials and LLM judges, with possible evaluator bias |
| R11 | [Gero et al., ownership by stage of AI writing support (2026)](https://scale.stanford.edu/ai/repository/planning-revision-how-ai-writing-support-different-stages-alters-ownership) | Let user choose direct-draft vs author-led coaching; AI assistance can trade off subjective ownership with quality | Study n=253 short essays, not universal conclusion for workplace documents |
| R12 | [Liu et al., writing-center-inspired Writor, CHI (2026)](https://doi.org/10.1145/3772318.3790292) | Targeted, non-directive feedback aligned to writer goals and reader view | Interview/expert-review design; no ablation proving a single prompt feature causes writing improvement |
| R13 | [Doshi & Hauser, Science Advances (2024)](https://pmc.ncbi.nlm.nih.gov/articles/PMC11244532/) | AI ideas improved some short stories but increased similarity across stories; guard against generic model cadence | Online short-story experiment; not a universal effect across genres |
| R14 | [Liang et al., Patterns (2023)](https://pubmed.ncbi.nlm.nih.gov/37521038/) | AI text detectors can be biased against non-native English writing; prohibit authorship classification by style | Bias evidence in studied detectors/samples, not all detectors in all languages |
| R15 | [SAMER Arabic Text Simplification Corpus, LREC-COLING (2024)](https://aclanthology.org/2024.lrec-main.1398/) | Arabic readability requires locale/morphology-aware treatment and human annotation; avoid English word-limit transfer | School-aged reader corpus of literary Arabic; cannot certify adult, scientific, or Algerian dialect readability |
| R16 | [Arabic readability review, ACM TALLIP (2023)](https://doi.org/10.1145/3571510) | Arabic readability differs by audience and language characteristics; don't use English readability formula as proof | Survey; no validation of this skill |
| R17 | [LLM-as-a-judge review, Artificial Intelligence Review (2026)](https://link.springer.com/article/10.1007/s10462-026-11652-0) | Treat automatic judgments as supplementary; mitigate order, verbosity, style and model bias | Review of evaluation approaches, not specific skill test |

## Official standards and practitioner guides

| ID | Source | Practical adaptation | Constraint |
|---|---|---|---|
| G01 | [ISO 24495-1:2023 official abstract](https://www.iso.org/standard/78907.html) | Reader-centered plain-language principles for most languages and text document types | Licensed standard: do not reproduce full text or assert compliance from an abstract |
| G02 | [ISO 24495-2:2025 official abstract](https://www.iso.org/standard/85774.html) | Plain-language legal explanation must preserve rights, duties and jurisdictional distinctions | Does not authorize substantive legal editing or legal advice |
| G03 | [ASD-STE100 official site](https://www.asd-ste100.org/) | Controlled technical English as a narrow safety/procedure inspiration | No controlled dictionary import; no STE conformance claim |
| G04 | [Google Developer Documentation Style Guide](https://developers.google.com/style) | Prefer local house style, domain consistency, accessible instructions, and global reader needs | Specific to documentation context, not literary norm |
| G05 | [GOV.UK content design guidance](https://guidance.publishing.service.gov.uk/writing-to-gov-uk-standards/plan-manage-content/understand-content-design/) | Start from what a reader must do and verify findability/usability | Practitioner guidance, not an experimental proof of this workflow |

## Open-source projects reviewed; **conceptual inspiration only**

| ID | Repository | Transferable pattern | Caveat |
|---|---|---|---|
| O01 | [Dodaios/ste80-humanizer](https://github.com/Dodaios/ste80-humanizer) | Two-pass spotting+clarifying; fidelity before style | Narrow English technical heuristics; no imported controlled dictionary |
| O02 | [blader/humanizer](https://github.com/blader/humanizer) | Diagnose clusters of generic AI-style language, over-regular formatting and weak specificity | No human-vs-AI authorship detection; no copied catalogs |
| O03 | [vale-cli/vale](https://github.com/vale-cli/vale) | Optional configurable prose linting with organizational term rules | Doesn't teach writing, auto-verify claims, or remove need for reader |
| O04 | [textlint/textlint](https://github.com/textlint/textlint) | Pluggable scoped natural-language checks | Requires custom plugins/rules; unsupported locale cases possible |
| O05 | [languagetool-org/languagetool](https://github.com/languagetool-org/languagetool) | Optional spelling/grammar warnings | Coverage, terms and privacy arrangements depend on configuration |
| O06 | [get-alex/alex](https://github.com/get-alex/alex) | Advisory respectful-language checks | Context sensitive and mainly English; avoid blind substitutions |
| O07 | [facebookresearch/EditEval](https://github.com/facebookresearch/EditEval) | Editing benchmark architecture and separated tasks | Code/data license and metric suitability require case-by-case review |
| O08 | [X-PLUG/WritingBench](https://github.com/X-PLUG/WritingBench) | Genre-diverse, task-specific evaluation prompts | LLM evaluator cannot independently certify human quality |

## Adoption decision

**Adopt now as low-risk editorial operations:** fact/claim conservation, reader task, language and audience adaptation, edit-mode separation, feedback-as-option, coherent paragraph relations, constraint-aware technical style, hard-gated evaluation, genre-specific negative-transfer tests. These are design choices supported or informed by the cited evidence, **not empirically validated causal improvements of this skill**.

**Conditional:** author-led coaching when desired, selective anti-pattern detection, optional local Vale/textlint/LanguageTool warning checks, domain glossary, user-approved voice card, research-backed writing structure when genre merits it.

**Reject as universal rules:** forced 20/25 word ceilings, always-active-voice, never-use-semicolons, fixed banlists, fake errors, automatic dialect insertion, one-template writing, LLM judge sole arbiter, "human author verified", fabricated source to improve specificity.

**Unresolved empirical questions:** Do users actually prefer revised text blind? Does training-style coaching increase user ownership in our setting? Does Arabic idiom improve without increased semantic drift? Does an added skill outperform an unrestricted GPT-6 direct writing request, or does it add complexity/negative transfer? Require prospective matched-prompt tests.
