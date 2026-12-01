# Research evidence and adoption decisions

**Review date:** 2026-11-28. **Candidate:** context-engineering v1.6, based on the delivered v1.5 archive (SHA-256 `7918b56a70b4ad1949ac01aca4e04276b73f95f07e063ea551faeb28d3397c62`).

## Executive assessment

The problem is not just storage or maximum context size. The working context can preserve a fact but fail to expose it to a receiver, expose it without supporting the relevant inference, preserve a result while dropping its premises, or preserve every fact while changing the next legitimate action. Errors can propagate from early assumptions, conflicting versions, lost process restrictions, faulty retrieval, and contaminated retained lessons. A useful prevention Skill should address these distinctions rather than claim to measure hidden context capacity.

The prior v1.5 already has strong semantic safeguards: target-relative sufficiency, source/exposure boundaries, exact premise and dependency preservation, conditional interfaces, historical/current distinctions, proactive anchors, selective repairs and handoff coordination. Its gaps are more operational: individually recoverable attempt records are not explicitly preferred to rolling narrative; pre-handoff forward intent and fact coverage are not separately checked; capture versus retrieval versus use failures are not explicitly diagnosed; the choice between compact and broader exposure is not concretely routed; there is no optional mechanical checker or fully specified behavioral comparison. This revision fills those gaps while retaining the original references and boundaries.

## Search method and evidence limits

Conducted six parallel Exa discovery workstreams (seven results requested per workstream), covering long-context degradation, conversation memory, agent compaction, recent agent research, vendor practice and retrieval/evidence. Then used multiple web search and targeted primary-source verification waves for established benchmarks, 2026 folding/compaction studies, contrary evidence, temporal retrieval, operation-level diagnosis and memory poisoning. Selected 30 primary research/engineering records below. The search is broad and purposive, not a systematic review; search counts are not counts of papers read. For most sources the official abstract or publisher summary was inspected; for a subset, original methods/results/limitations or product documentation were also inspected. No paper's model experiment was reproduced here. Recent preprints are provisional; use them as scoped evidence, not certification. One search lead, *Continuous Context Management* (arXiv:2609.35540), was not independently retrieved in the web verification pass and is not used for adoption claims.

## 1. Long-context failure and multi-turn behavior

| ID / primary source | Observed evidence (reported by source) | Transfer / limits |
|---|---|---|
| R01. Liu et al., [Lost in the Middle](https://aclanthology.org/2024.tacl-1.9/) (TACL 2024; abstract) | Relevant material's position affected performance in multi-document QA and key-value retrieval. | Reintroduce task-critical context near use where possible; does not establish a universal placement strategy or a native ChatGPT prompt control. |
| R02. Hsieh et al., [RULER](https://arxiv.org/abs/2404.06654) (2024; abstract) | 17 models on 13 tasks; easy needle recall did not capture degradation in harder multi-hop/aggregation settings as length increased. | Test relationships and next operations, not only recalled facts; no capacity inference for current models. |
| R03. Kwan et al., [MT-Eval](https://aclanthology.org/2024.emnlp-main.1124/) (EMNLP 2024; publisher abstract) | 1,170 multi-turn queries across recollection, expansion, refinement and follow-up; distance and error propagation were implicated in degradation. | Evaluate realistic continuations and revisions, not just fact retrieval. |
| R04. Laban et al., [LLMs Get Lost In Multi-Turn Conversation](https://www.microsoft.com/en-us/research/publication/llms-get-lost-in-multi-turn-conversation/) ([arXiv](https://arxiv.org/abs/2505.06120), 2025; ICLR 2026 publication listing and abstract) | Reported average 39% decline over six generation tasks in over 200,000 simulated conversations; early assumptions and failure to recover were major contributors. | Recover affected reasoning from verified premises after a correction; distinguish dialogue underspecification from memory loss. Not a general 39% degradation rate. |
| R05. Modarressi et al., [NoLiMa](https://arxiv.org/abs/2502.05167) (2025; abstract) | Retrieval became difficult when question and evidence lacked literal word overlap. | Include aliases and semantic relations in retrieval keys; exact-match recall is insufficient. |
| R06. Hong et al., [Context Rot](https://www.trychroma.com/research/context-rot) (Chroma technical report, July 2025; focused versus full LongMemEval experiment section) | 18 models evaluated across experiments; in a selected LongMemEval subset, focused evidence gave stronger results than long inputs containing distractors. | Use focused context when sufficient, but the focused material was curated with benchmark knowledge. Do not infer a universal context size or transfer the scores. |

## 2. Retrieval, temporal updates and evidence use

| ID / primary source | Observed evidence (reported by source) | Transfer / limits |
|---|---|---|
| R07. Wu et al., [LongMemEval](https://proceedings.iclr.cc/paper_files/paper/2025/hash/d813d324dbf0598bbdc9c8e79740ed01-Abstract-Conference.html) (ICLR 2025; abstract) | 500 questions assess extraction, multi-session and temporal reasoning, updates and abstention. Session decomposition, fact-augmented indexing and time-aware queries helped in their memory pipeline. | Retain addressable records with aliases and temporal scope; retrieve exact updated facts or abstain on unresolved gaps. |
| R08. Maharana et al., [Evaluating Very Long-Term Conversational Memory of LLM Agents (LoCoMo)](https://aclanthology.org/2024.acl-long.747/) (ACL 2024; abstract) | Long conversations across many sessions expose temporal and causal challenges; tested long-context and RAG approaches remain imperfect. | Preserve event relations and test cross-session reasoning. Do not equate long history with reliable memory. |
| R09. Li et al., [Retrieval Augmented Generation or Long-Context LLMs?](https://arxiv.org/abs/2407.16833) (2024; abstract) | Long-context approaches outperformed tested RAG approaches on average under sufficient resources; hybrid routing offered a trade-off. | Retain an expansion path when targeted retrieval misses distributed dependencies; no universal winner. |
| R10. Hagstrom et al., [CUB](https://aclanthology.org/2026.acl-long.1151/) (ACL 2026; abstract) | Seven context-utilization techniques across 11 models and three datasets/tasks; methods often failed across context types and synthetic tests overstated performance relative to realistic settings. | Include distractors, contradicted priors and real work in evaluation; do not adopt a universal manipulation heuristic. |
| R11. Banerjee et al., [The Bottleneck Is Retrieval, Not Reading](https://aclanthology.org/2026.findings-emnlp.2222/) (Findings EMNLP 2026; abstract) | Evidence-based QA experiments found similarity retrieval can return some but not all needed chunks; chunking can lose identity and reference information. | Check every necessary member of a source join and recover source-level identity; answer-only scoring hides grounding defects. |
| R12. Wu et al., [LongMemEval-V2](https://arxiv.org/abs/2605.12493) (May 2026 preprint; abstract and introduction) | 451 questions test state, workflows, environment gotchas and premise awareness; file-based agent gathering reported stronger average accuracy than tested retrieval baseline, with latency cost. | Retain useful workflow evidence, failed attempts and premise conditions; no requirement to deploy a file agent or copy the benchmark system. |
| R13. Liu et al., [EvalMem](https://arxiv.org/abs/2609.22231) (September 2026 preprint; abstract and opening framework) | Separates encoding, retrieval and generation defects. Retrieval was the most frequent attributed failure in tested memory systems. | Diagnose observable capture, access, retrieval, exposure and inference separately; our extended action/applicability distinctions are design adaptations. Do not infer hidden stages. |
| R14. Pan et al., [LLMLingua-2](https://aclanthology.org/2024.findings-acl.57/) (Findings ACL 2024; abstract) | Trained extractive compressor reported efficient compression across tested tasks. | Favors preserving exact critical spans over paraphrase when appropriate. Do not import trained compressor results, compression ratios or accuracy guarantees into a conversational Skill. |

## 3. Reversible folding, compression and adversarial evidence

| ID / primary source | Observed evidence (reported by source) | Transfer / limits |
|---|---|---|
| R15. Sun et al., [Scaling Long-Horizon LLM Agent via Context-Folding](https://arxiv.org/abs/2510.11967) (2025 preprint; abstract) | A trained agent decomposes subtasks and collapses their intermediate history; reported smaller active context with competitive task outcomes. | Fold completed/paused attempts, not critical open dependencies. The Skill does not implement FoldGRPO or manipulate the native prompt. |
| R16. Li et al., [ACM: Agentic Context Management](https://arxiv.org/abs/2607.23809) (July 2026 preprint; abstract and Exa method excerpt) | Agent-initiated compression plus an external raw-message archive and query tool; experimental and training pipeline results. | Keep permitted original records re-enterable, trigger at useful boundaries rather than rigid thresholds. Archival byte retention is not semantic losslessness or access guarantee. |
| R17. Su et al., [ReFold](https://arxiv.org/abs/2610.07863) (October 2026 preprint; abstract and introduction) | Reversible rendering of append-only history; reported reductions in tokens and cache use across tested agents. | Separate active view from raw record, use exact duplicate references and reversible folds. ChatGPT Skill cannot install a rendering layer or claim runtime savings. |
| R18. Chen et al., [Slipstream](https://arxiv.org/html/2605.08580v1) (May 2026 preprint; methods 4.1-4.3 and abstract) | Evaluates compaction against continuation on original context. Statement and plan consistency can fail separately. Reports up to 8.8 percentage-point accuracy increase on coding/browsing benchmarks; finite validation windows miss some late failures. | Record a source-grounded action contract and separately check required facts and intent. Our sequential, visible-source procedure is an adaptation, not asynchronous implementation or independent-agent evaluation. |
| R19. Tam et al., [Demystifying the Autoresearch Harness](https://arxiv.org/abs/2611.28244) (November 20, 2026 preprint; methods 3.2-3.4, Table 1, limitations) | In six model-benchmark combinations, individually addressable attempt folding beat recency truncation by 8.6% average relative metric change; rolling compaction averaged 0.3%. Tested structured sequential autoresearch on ML and CUDA tasks; interactive agents and cross-task skill transfer not evaluated. | Prefer independent attempt records with optional unfolding in sustained discovery. Do not delete user Skills based on this paper's separate task-local lesson-pruning experiment. |
| R20. Salle et al., [Benchmarks Are Surprisingly Compaction-Friendly](https://arxiv.org/abs/2610.31778) (October 22, 2026 preprint; abstract/introduction) | In fixed OpenCode scaffold, five compaction strategies did not beat default self-summarization on the examined long-horizon benchmark setup. More aggressive dropping hurt some models. Process constraints were especially vulnerable in real user-agent conversation analysis (roughly six times more often lost than product specifications). | Protect process rules explicitly; do not make compression mandatory or assume model/benchmark gains transfer. Provides important counterweight to R15-R19. |
| R21. Min et al., [Toward Reliable Context Compression for Long-Horizon Agents](https://arxiv.org/abs/2608.06503) (August 2026 preliminary preprint; abstract/introduction) | Reports recurrent compression can increase repeated exploration, blocked actions and instability. TRACE tests boundary-local paired continuations; early AppWorld results. | Test actual next operation at compaction/handoff boundaries where appropriate; compare on matched initial state. Do not promise identical trajectories or general success. |
| R22. Nguyen et al., [CliffCompaction](https://arxiv.org/abs/2609.26779) (September 2026 preprint; abstract) | A scaffold strategy uses original content rather than rewriting earlier summaries; reports efficiency and task-specific gains. | Avoid cumulative re-summarization of critical information and rebase on originals. Do not copy implementation or claim its runtime gains. |

### Direct comparison of reported folding vs rolling compaction (R19, Table 1)

These are *relative changes in the paper's distinct benchmark metrics* against its baseline, not percentage-point improvements in accuracy or measurements of this Skill. Average is the authors' average across six settings.

| Benchmark / paper model | Folding | Compaction |
|---|---:|---:|
| MLE-Bench / gpt-oss-120b | +7.9% | +1.6% |
| MLE-Bench / gpt-6-luna | +4.2% | +0.3% |
| MLE-Bench / gpt-6-sol | +1.6% | -1.7% |
| KernelBench / gpt-oss-120b | +10.3% | -0.9% |
| KernelBench / gpt-6-luna | +19.2% | +0.7% |
| KernelBench / gpt-6-sol | +8.3% | +1.9% |
| Reported mean | +8.6% | +0.3% |

This supports a promising design candidate for similar iterative discovery tasks. It does not resolve whether folding beats well-engineered original-source summaries in other workflows; R20 uses a different scaffold, models and task family and is not a contradictory replication. Preserve the option of full coherent source exposure or native supported compaction. Retention of original records has a value even without a performance gain, but only while actual authorized access survives.

## 4. Engineering practice and host boundaries

| ID / primary source | Reported guidance or interface | Transfer / limits |
|---|---|---|
| R23. Anthropic, [Effective context engineering for AI agents](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) (September 2025; engineering article) | Curate high-signal context, dynamic retrieval and long-horizon management. | Use minimal sufficient context, examples and conditional retrieval, not a fixed token quota. Practitioner guidance, not randomized validation of this Skill. |
| R24. Anthropic, [Effective harnesses for long-running agents](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents) (November 2025; implementation experience) | Initializer and incremental worker with progress artifacts, version history and explicit feature checks. | Keep state separate from narrative; leave verified work in resumable form. Existing Long-Horizon Executor owns execution, not this Skill. |
| R25. Anthropic, [Harness design for long-running application development](https://www.anthropic.com/research/harness-design-long-running-apps) (March 2026; architecture and example sections) | Structured contracts and handoffs; model-dependent need for resets; evaluator/agent architecture can be much more costly than a single run. | Use explicit boundary contracts and optional independent checks; no unconditional reset or multi-agent ceremony. |
| R26. OpenAI, [Compaction API guide](https://developers.openai.com/api/docs/guides/compaction) (accessed November 2026; API documentation) | Responses API supports server-side and standalone compaction with specific state/opaque-item contracts. | Only for authorized API hosts with documented controls. A ChatGPT Skill cannot inspect opaque state or change its native context window through these instructions. |
| R27. OpenAI, [Run long horizon tasks with Codex](https://developers.openai.com/blog/run-long-horizon-tasks-with-codex) (February 2026; author-reported engineering experiment) | Durable spec, plan, constraints and status files aided a long coding run. | Separate governing goal and evidence from task log. No generalized time or success claim. |
| R28. OpenAI, [Shell + Skills + Compaction](https://developers.openai.com/blog/skills-shell-tips) (February 2026; developer guide) | Describes composable Skills, shell and server-side compaction in Responses API. | Use available host tools explicitly; not evidence ordinary chat Skills can intercept or manage compaction. |

## 5. Trust and persistent memory boundaries

| ID / primary source | Observed evidence (reported by source) | Transfer / limits |
|---|---|---|
| R29. Dong et al., [A Practical Memory Injection Attack against LLM Agents](https://arxiv.org/abs/2503.03704) (2025; abstract) | Demonstrates harmful behavior can result from poisoned retained interaction records in tested memory agents. | Keep retrieved content and proposed lessons outside current instruction authority; revalidate scope before operational reuse. No attack implementation or security certification. |
| R30. Dash et al., [From Untrusted Input to Trusted Memory](https://arxiv.org/abs/2606.04329) (June 2026 preprint; abstract) | Systematic study identifies multiple memory write channels and reports increased exposure in more aggressive memory-write/retrieval agents. | Capture only needed, authorized records; no automatic rule promotion, broad persistence or replay of old approval. Specific implementation controls belong to security owners. |

## 6. Source-to-operation adoption matrix

| Change | Evidence basis | v1.5 coverage | v1.6 decision |
|---|---|---|---|
| A. Protect product AND process constraints | R04, R18, R20, R24, R25 | Strong general authority rules; not a distinct protected envelope | Adopt explicit envelope and current/historical scope check. |
| B. Individually recoverable attempt capsules | R07, R12, R15-R17, R19, R22 | Sources, negative results and branches already preserved | Refine with per-attempt digest + original locator, parent links, conditional folding and re-entry. |
| C. Two-channel continuation validation | R02, R18, R21, R25 | Critical anchors checked; next action preserved | Adopt separate fact/dependency and intent/operation tests plus small optional probe. |
| D. Diagnose loss vs retrieval vs wrong use | R03, R04, R07, R10-R13 | General source exposure and repair distinctions | Adopt explicit operation-level diagnostic ladder, no hidden-state attribution. |
| E. Adaptive context exposure | R01, R05-R06, R09-R11, R14, R23 | General target-sensitive selection | Adopt concrete retrieval expansion and full-source fallback. No fixed ratios. |
| F. Repair propagated assumptions | R03-R04, R20-R21 | Selective dependency refresh | Explicitly restart affected inference from verified premises, not previous conclusion. |
| G. Provenance-aware memory write | R07, R29-R30 | Existing evidence/authority separation | Add explicit guard against automatic operational promotion or replay of retained lessons. |
| H. Exact anchor/alternative route checker | Existing v1.5 conditional-interface mathematics; inspired by R18 and R21 | No mechanical checker in delivered archive | Implement optional deterministic local tool for declared DAG/OR-AND routes and exact record comparisons. Original code here; not source system reproduction. |
| I. Behavioral evaluation design | R02-R04, R07-R10, R13, R18-R21, R25 | 12 prospective cases; no live comparison | Add prospective matched direct/v1.5/v1.6 evaluation across retention, use, continuation, recovery, and burden. No live trial claimed. |

### Deliberately not adopted

- Native context-window manipulation, live remaining-capacity claims, hidden compaction detection or background monitoring: not established for ordinary ChatGPT Skills (R26-R28 are API/harness controls).
- One universal folding, compression or reset policy: R09, R20 and R25 show task/host/model differences. Keep a reversible option and use risk-sensitive checks.
- Automatic deletion, consolidation or promotion of installed Skills: R19 studies task-local lessons in a specific harness, not user-owned persistent Skill libraries. Retain user authority and evidence boundaries.
- Fixed token counts, compression ratios, benchmark performance promises, forced multi-agent review and universal scoring: unsupported transfer; additional overhead can itself degrade work.
- Automatically copying full transcripts across projects or storing everything: privacy, source access and trust boundaries still apply; use minimum necessary authorized evidence.

## 7. Validation and next evidence

The executable checker is an original mechanical aid, not an implementation of Slipstream, ReFold, EvalMem or any cited paper. Its success can establish exact comparison against a supplied contract, not contract truth or live model retention. See the local test script and the separately supplied validation receipt. The research-based additions are candidate methods: the current review does not establish their causal effect on GPT-6.2, on long ChatGPT conversations, or on scientific creativity. See the behavioral-evaluation reference for a prospective comparison against both strong direct use and the prior v1.5 Skill. Adopt conditionally based on observed improvements and negative transfer, not on the literature alone.
