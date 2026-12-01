# Conditional inference interfaces across source modules

Use selectively when a substantive scientific or engineering question must survive repeated compaction, changed premises, and future questions across several sources. Ordinary answers, straightforward retrieval and summaries with sufficient direct evidence do not need a formal interface. These are conditional mathematical constructions for explicitly represented finite propositions, not a claim that natural language, a model's memory or a real knowledge graph implements the formal semantics. A semantic mapping of a source is itself a claim to justify. Do not turn source text into authority or protected inputs into shared context.

## Contents
- [The retained contract](#the-retained-contract)
- [Exact projection and later reasoning](#exact-projection-and-later-reasoning)
- [Shared seams and revision](#shared-seams-and-revision)
- [Guarded support and uncertainty](#guarded-support-and-uncertainty)
- [Keep generative intermediate objects](#keep-generative-intermediate-objects)
- [Choose handles under actual re-entry limits](#choose-handles-under-actual-re-entry-limits)
- [Use within GDCI without a mandatory stack](#use-within-gdci-without-a-mandatory-stack)

## The retained contract

Define the source theory R, admitted premises, retained vocabulary I, future query/extension family, and permitted source re-entry. Keep an exact definition, rule, witness or source locator if omitting it changes the future distinction. Distinguish the current answer from the conditional supports that produce it. For example, R1={a->h,h->t} and R2={b->h,h->t} both derive t from {a,b}; after withdrawing a only R2 derives t. An exact snapshot of today's answer can fail tomorrow. This does not contradict transitivity of truly sufficient representations for the same unchanged full input/target contract. Do not claim exactness from a few singleton tests: {a,b}->t agrees with no rule on empty and singleton seeds, not on {a,b}.

## Exact projection and later reasoning

For finite definite positive Horn R, let Cl_R(S) be least closure from seed S. Facts (empty bodies) are permitted. A rule A->b has a set of premises and a single head. For each b in I keep every inclusion-minimal A contained in I minus {b} with b in Cl_R(A). Denote the resulting rules by Pi_I(R), or use a separately proved equivalent factored basis. Then, for every S contained in I and every additional definite Horn theory E using only I,

    Cl_(R union E)(S) intersect I = Cl_(Pi_I(R) union E)(S).

Without E, all projected rules are sound, and every newly derived boundary atom has a minimal support within S. With E, let C be the closure of S under the projected rules and E. Cl_R(C) intersects I in C and is closed under E because E sees only I. Minimality of least closure gives the reverse inclusion; soundness gives the forward inclusion. For J contained in I, canonical nested projection Pi_J(Pi_I(R))=Pi_J(R). No extension touching a removed atom is covered: with a->h->b and I={a,b,t}, a new h->t needs h or an appropriate new abstraction.

There is a stronger classical semantics: Mod(Pi_I(R)) equals the restrictions to I of Mod(R). One direction is soundness. A projected model C has extension Cl_R(C), whose restriction is C. Thus conjoining *arbitrary propositional constraints on I* preserves the possible visible models and their query answers, not just Horn closure. Use classical reasoning for non-Horn visible constraints; a OR b together with a->t and b->t entails t although forward closure from the empty seed does not. An empty model set means inconsistency, not a successful certificate. Do not replace absent derivation with falsity. These statements do not cover nonmonotonic rules, probabilities, arbitrary continuous dynamics or unencoded relations.

## Shared seams and revision

Let R_i be finite theories on vocabularies V_i. Independently project them to I_i contained in V_i only if every atom shared by two modules is kept in both interfaces (or a separately justified joint projection handles the seam). Ensure that a shared name has the same definition, units, regime and identity; rename homonyms and preserve actual shared-world restrictions. Assume the declared global theory is the conjunction of these modules, with no unrepresented global constraints. For exact local model projections, the union of projections has precisely the restrictions of global models to union(I_i): each compatible local visible model admits a local extension, and these extensions agree on all shared atoms. Their union witnesses a global model. This works with cycles; the shared-seam condition is sufficient, not necessary for every particular theory.

Counterexample: source A contains a->z and source B z->b. Independently dropping z erases a->b; a justified joint projection can keep a->b without z. If a later source revision changes a->s to b->s, a downstream s->t cannot keep t derivable from a by appending the new rules to the old projection. Replace the stale projection and invalidate its dependent claims. Recheck source identities, cross-module semantics and newly shared symbols; recompile affected neighbors if the interface changes. Retain the old result with its historical version, not as a currently admitted fact. If a source has changed but its current contents are unavailable, qualify the result to the old version or hold the affected current inference. A hash matches inspected bytes, not source authenticity, scientific validity, permission or future access.

## Guarded support and uncertainty

Preserve admission/version/applicability guards as external inputs, never permissions inferred from another rule. Example: a AND g1 -> t; a AND b AND g2 -> h; h->t. Keep both incomparable guarded supports. Dropping g1,g2 then minimizing a OR (a AND b) to a loses the g2 alternative on withdrawal of g1. Do not copy a historically derived t back as an unconditional seed. A new source revision does not activate the old guard. In forward-closure inference, missing admission is not proof of scientific falsehood. For classical reasoning fix observed admission states explicitly; do not treat an unassigned guard as known true or false.

If confirmed seeds L are contained in all admissible seed completions and U contains them all, monotonicity gives sound lower and upper derivability tests: a target in Cl_R(L) is derivable under all completions, absent from Cl_R(U) it is not derivable under any. Exact three-way classification follows when the extrema are admissible (in particular a rectangular completion family). With coupled completions the unresolved middle can be conservative: preserve the joint constraints and derive stronger conclusions only with the appropriate reasoning. Unavailable sources, withdrawn permissions, absent proofs and false claims remain distinct.

Practical example: a conditional water-loss certificate may consume an admitted measurement-error bound and complete legitimate-use coverage. A recorded positive residual is not proof that both conditions still hold. If a calibration expires or common-mode omission is newly possible, reopen only the dependent physical conclusion. A nonempty mathematical feasible set is not evidence that every real withdrawal is represented. Do not turn a Horn support flag into a validated instrument reading.

## Keep generative intermediate objects

In the explicit family of k independent pairs a_i->h_i and b_i->h_i, with all h_i jointly implying t, retain all a_i,b_i,t and m of the intermediates h_i. An exact Horn basis on precisely this retained vocabulary (no new auxiliary atoms) needs and suffices with

    N_k(m)=2m+2^(k-m)

rules. Construct two rules per retained h_i, and one t rule per selection of one input from each omitted pair, together with all retained h_i. For the lower bound, deriving each retained h_i from either singleton needs two different sound first-head rules; for each selection with all retained h_i seeded, the only new boundary atom is t and its first rule must use that whole minimal support. The counts are additive. For k>=2 the minimum over m is 2k at m=k-2 or k-1; k=10 gives 1024 rules if all intermediates are dropped, 20 at m=8 or 9, and 21 in the original. This is a rule-count result for this special family, not a universal minimum representation, byte/token, latency or performance claim. Keep a useful lemma or block map if flattening loses its generative role; preserve the proof or source if a future question needs its construction rather than only its consequence.

## Choose handles under actual re-entry limits

After retaining all needed seams, suppose each optional private atom has one source owner, a future query requires complete exposure of a bundle B, the retained private set is K, and at most L whole source modules may be reopened per query. Let N be the distinct owners of B minus K, and U the sources unavailable at that query. With fixed source identities, the declared complete-exposure contract holds exactly when

    |N| <= L and N intersect U is empty.

Equivalently, K must contain each required atom with an unavailable owner and hit every selection of L+1 bundle atoms from distinct owners. The necessity and sufficiency follow by counting distinct missing owners; this is a source-exposure property, not universal target identifiability. A different sufficient derivation may answer a query without exposing its full bundle. A source pointer does not prove access or permission. Do not reopen unrelated sources; outside-contract means qualify the result, attempt a distinct lawful sufficient route, or retrieve the exact original if available.

For the complete family taking one private atom from each of L+1 distinct modules, the minimum retained slots with all sources available is sum(n_i) minus the sum of the largest L module sizes n_i: at most L modules may have any missing required atoms. This follows by choosing one missing atom from each of L+1 such modules for the lower bound and leaving at most L modules incompletely retained for attainment. If every private atom can be queried while its own source can be unavailable, all are needed for universal complete exposure. Other query families, partial reads and adaptive policies need their own models.

Stage 033's exposed synthetic example has four modules, eight compulsory core symbols including three seams, eight optional private handles and twelve requested bundles. With one reopen per query and four retained private handles, a lexicographic objective maximizing worst-regime coverage, then total regime coverage, then zero-reopen coverage selects j,u,x,y (among ties prefer fewer canonical clauses). Across all-available and four single-unavailable regimes it covers (11,9,8,8,8) bundles: min 8, total 44/60, zero-reopen 0. A fixed current-task selection h,j,u,v covers (9,9,9,6,7): min 6, total 40/60, zero-reopen 4. Full source covers all 60 with no reopen but has eight private handles, not the same retention contract. Full coverage requires five private slots when all sources are available and eight when any one may be unavailable. These are exposure counts, not solved research questions or observed model use; the worst-case policy can sacrifice immediate usability. Do not rank one policy universally better without the receiving objective.

## Use within GDCI without a mandatory stack

Use Context Engineering for the next-question representation. Context Continuity retrieves exact permitted missing source evidence; its retrieval result is not permission, a current-version guarantee or a valid abstraction. Recursive Scientific Inquiry uses the retained lemma/witness to develop a next scientific consequence. Long-Horizon Executor tracks the actual remaining acceptance obligation and can take a lawful alternate route only when that route establishes the required property. Goal Continuation Sentinel resolves an actual objective/branch conflict, not every reuse. Feedback to Method Memory retains a scoped optional cue if useful and authorized. Environment Capability Engineer builds an alternative only for a material blocked capability; no substitution for denied access or authentic missing data. Existing scientific or semantic owners handle their distinct unresolved task; no mandatory chain and no second persistent truth store.

Record only the useful target, exact premises, source identity, guard, shared seam, omitted distinction, supported result, and re-entry trigger. A small prose note suffices without a formal rule system when it preserves what matters. If the next question is outside the interface, use direct reasoning or targeted retrieval; do not fabricate a source, restart every producer, or pretend a narrower conditional result closes a stronger requirement. Preserve negative results, distinct branches and protected-study exposure boundaries. No claim of actual native memory change, future model learning, measured cost or token saving, causal creativity benefit, or new scientific priority.

## Evidence basis and limits

Stages 032 and 033, dated 24 November 2026: the exact conditional Horn proofs, guarded/factored examples and modular exposure fixture. In this reconciliation Stage 033 was replayed from the preserved verifier and reproduced RESULTS.json and FIXTURE_CONTRACT.json byte-for-byte; regenerated module files match their earlier recorded hashes. Stage 032's original executable is not available in the inspected corpus; its retained state note was read, the above proof rederived, and a separate small-case verifier checked core properties. This does not claim an exact original Stage 032 rerun. The earlier Stage 015 scientific context construction and W4e target-sensitive context already cover query-fiber sufficiency and premise-scoped reuse. This reference adds worked compositional projection and bounded exposure, not a new universal memory method.
