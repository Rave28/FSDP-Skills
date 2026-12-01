# Preserve capabilities while inventing

Use these two optional operations only when they address the actual question. They refine existing representation-change and composition cues; they are not new universal stages. Unrestricted direct reasoning may use either. Mathematical validity of the examples does not show that prompting with them improves a model.

## 1. Preserve future actions, not just current answers

**Trigger:** simplify a state space, reuse a symmetry, transfer a construction, or compress a memory that will support later decisions.

**Operation:** specify what must remain answerable or executable after the change. Separate preserving the present target from preserving allowed future operations. Ask for a lifting map from a reduced solution back to an admissible original solution when constructing objects, rather than merely matching summary statistics.

For a map q:X→Z and target f:X→Y, a reduced target f_bar with f=f_bar∘q exists exactly when f is constant on every fiber of q. Proof: necessity follows by substitution; sufficiency defines f_bar(q(x))=f(x), which is well-defined by fiber constancy. Define f_bar only on q(X), or explicitly extend it outside the image.

That is insufficient for sequential design. For each deterministic action a:X→X, an action a_bar on q(X) satisfying q∘a=a_bar∘q exists exactly when q(x)=q(y) implies q(a(x))=q(a(y)). The same fiber argument proves this. If actions are state-dependent, also preserve their applicability and admissible lifts. Stochastic systems require a corresponding transition-law condition; deterministic examples do not prove it.

**Failure witness:** take X={0,1,2}, q(x)=x mod 2 and f=q. Compression perfectly preserves the current target. Allow a(x)=min(x+1,2). States 0 and 2 have equal summaries but q(a(0))=1 and q(a(2))=0. No deterministic reduced action exists. Consequently q cannot in general support planning even though it answers the current question correctly. Refining its even fiber into {0} and {2} restores this example. Do not split a fiber if the lost distinction is irrelevant to every required action/target.

**Useful consequence:** a failed compression can specify which distinction to retain. A valid representation change needs neither full reconstruction of the original object nor arbitrary preservation of everything; it needs preservation of the capabilities actually claimed.

**Limits:** an analogy, equal optimum or matching outputs on sampled inputs alone does not establish lifting, feasibility, or action preservation. These conditions are mathematical tools, not an assertion that every creative task should become a state-space problem.

## 2. Scope rejection to the examined horizon

**Trigger:** a combination or prerequisite is being discarded because neither component helps immediately, or a greedy rule is being described as proving no useful continuation exists.

**Operation:** inspect the proposed interaction or short sequence when there is a concrete reason it may help. State which actions, orderings and horizon were considered. Do not require exhaustive search for ordinary exploration; reserve an impossibility or optimality claim for the scope actually established. A partial search failure means not found, not impossible.

**Exact witness:** let unknown (A,B) range over {0,1}² and target Y=A XOR B. Reading A alone or B alone leaves both target values compatible with every possible reading. Reading both identifies Y. Under worst-case count of remaining target values, initial uncertainty is 2; either single action leaves 2; the pair leaves 1. Thus zero single-action gain cannot rule out a useful sequence. No probability model is needed for this set-based result.

**Useful consequence:** preserve a justified prerequisite or complement even when its isolated score is zero. Consider action order and dependencies when composing operations. The result does not require forcing multi-step work after an already adequate answer, nor does it say all combinations help.

**Limits:** monotonicity, diminishing returns and additivity are assumptions, not defaults. In a separate model-comparison study, a successful bundle does not attribute its gain to either component. For scalar outcomes and an explicitly chosen additive scale, the descriptive interaction is y11-y10-y01+y00; a causal interaction claim additionally needs a valid comparison design. Nonlinear score scales can change interaction interpretation.

## Evidence and provenance

These are elementary derivations and deliberately small public development examples, not new scientific discoveries. The local FSDP record RECONCILIATION_REVIEW.md (13 November 2026) reports complementary stochastic-pump controls; EVIDENCE_AND_CHANGES.md reports useful secondary capabilities and temporal attribution limits. Those reports motivate relevance but were not rerun here. Earlier conversation memory reports an XOR planning correction; the four-state example above is reconstructed and checked directly, without claiming reproduction of that implementation.

On 16 November 2026 a local exhaustive Python check verified the three-state action witness, its refined representation, the four XOR states and all possible readout branches, and both fiber criteria separately: 64 map–target pairs and 216 map–action pairs for every binary map/target and every action on a three-element X. This checks finite examples, not the general theorem, which is justified by the derivations above. No new model-behavior comparison, external research or independent-agent test was run for this revision.
