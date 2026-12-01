# Target-sensitive context and safe narrative reset

## Preserve information relative to a downstream question

A context summary is a representation, not a truth certificate. If two admissible source states map to the same summary but give different answers to the receiving query, the summary alone cannot determine that query. Keep a distinction, original excerpt, or re-openable source that resolves it; otherwise report the ambiguity. This is an analytical sufficiency criterion, not a measured model-performance claim.

Example: W1={(0,1),(1,0)} and W2={(0,0),(1,1)} both have marginal sets {0,1} for x and y. A note retaining only those marginals preserves the range of x, but cannot answer whether x+y=1 in every compatible world. Keep the joint relation or the original admissible set. If a reader needs only the range of x, the smaller representation is sufficient. Do not transport the equality to a new intervention unless the model supplies that bridge.

## Reuse a prior result under its actual conditions

Suppose a prior proof established P under A and B. The new task retains A but changes B. Preserve the proof as a conditional result; do not import P as a current unconditional conclusion. Recover the exact dependency on B, then find a replacement premise, valid narrower theorem or counterexample. The new task may still consume an unaffected lemma. Include original source/version and evidence type when they matter.

## Optional reset capsule

Use prose or a compact note when the old research narrative is crowding the actual problem. Include:

- Target and governing constraints (including frozen boundaries when applicable).
- Exact surviving claims, with premises, quantifier, regime and evidence locator.
- Decisive admissible counterexample or failed operation, including what it rules out and what it does not.
- New assumption or open branch that changes the problem; distinguish a known fact, hypothesis, source report and unknown.
- One next useful transformation and the source needed to perform it.

Retain a reference to full prior evidence where it is actually accessible. Keep omitted details explicitly uninspected or outside the receiving question, rather than representing them as false. Do not dump a full account history into a task. Do not pass hidden answers or researcher-only information to a protected participant arm. A reset proposal is not a change to native conversation state.

## Bind evidence to the actual receiving context

When a claim is about what a specific answer, agent, decision or evaluation could derive from retrieved or handed-off material, distinguish (a) material present in a corpus or accessible source, (b) material actually retrieved or inspected, (c) material demonstrably delivered to that receiver before the decision, and (d) material that supports the asserted proposition under the applicable scope. These are different relations. A retrieval invocation, valid source ID or quote found elsewhere in a store does not establish delivery or entailment. A delivery event does not prove that the receiver used the information. Do not attribute a later researcher's source access to an earlier receiver.

For a consequential source-grounded output or context transfer, bind each necessary evidence item to its source revision, span/locator or content identity, receiving query/task and observed delivery when the claim depends on delivery. A stable source name, URL or chunk ID can refer to changed text: recheck the revision or content before reusing old bindings. Check whether the specific supplied passage supports the claim and its conditions, not merely whether some passage from the same source can be located. If a needed item is outside the delivered subset, obtain and admit it through a permitted route before using it as current evidence, or label it separately as an independent derivation, later evidence or unresolved gap. Do not backfill an earlier exposure record with subsequently found material. Preserve permission, information timing and protected evaluation boundaries.

Example: a store contains two versions of a policy; the earlier receiver was shown only the 2025 clause allowing 30 days, while a later reviewer retrieves the 2026 clause allowing 14 days. Both quotes are genuine. The new quote can support a current-version answer if that version is applicable, but cannot establish that the earlier receiver had the 14-day clause. Conversely, a delivered 14-day clause about a different population does not entail the target claim. In a source-constrained task, a relevant passage not supplied to the receiver remains an exposure gap. In an ordinary open reasoning task, use independently justified knowledge or newly accessed evidence directly when allowed; no closed-world refusal policy, mandatory typed packet or retrieval log is required.

Design basis (static source inspection, not a runtime or model-benefit claim): Agentic Typed RAG's `retrieve_evidence` returns a typed set of chunks and the tool records retrieval events; `validate_grounded_answer` checks that retrieval occurred but `_valid_citations` resolves against the full knowledge base, not the actual returned chunk set. `document_chunks` derives identifiers from source/locator/index and `add_chunks` skips existing keys. A successful store lookup therefore does not alone establish current retrieval membership or revision identity. See [agent.py](https://github.com/Arindam200/awesome-ai-apps/blob/147939c6022029d2ea3caf425f46539df034e372/rag_apps/agentic_typed_rag_llamaindex/agent.py) and [rag.py](https://github.com/Arindam200/awesome-ai-apps/blob/147939c6022029d2ea3caf425f46539df034e372/rag_apps/agentic_typed_rag_llamaindex/rag.py). Transfer the binding distinction, not the application's retrieval threshold, closed-world prompt or implementation.

## Evidence and omission boundaries

Track original, derived and report-only sources separately. An exact hash matches bytes, not the proposition or live deployment. A more recent summary does not supersede executable truth; a later binding decision can change permissions without changing historical evidence. A failed search is limited to its queried surfaces and vocabulary. Mark material missing or inaccessible primary sources rather than inventing replacement evidence. Expand context when the missing distinction changes the answer. Use source-coverage-cartographer only for an actual broad coverage question, not every retrieval.
