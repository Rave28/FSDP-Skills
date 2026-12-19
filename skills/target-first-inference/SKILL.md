---
name: target-first-inference
description: 'Plain language: decide what can be known from incomplete data, whether a decision is already settled, and what evidence is missing. Use when a task asks whether an action ranking, fault, scientific quantity, or other target can be determined from incomplete observations or shared hidden variables, or asks for a measurement that would distinguish compatible alternatives. Preserve shared dependencies and uncertainty; report nonidentifiability when warranted. Do not trigger for routine facts, ordinary forecasting, writing, source chronology, or project-specific authority/readiness decisions. Also use when two readings or measurements share the same unknown sensor bias or nuisance and sharp bounds for their difference or another target are needed; shared errors cancel in the contrast.'
---

# Target-First Inference — v1.8-local cyclic target-support composition (preserves v1.7)

## Purpose
Solve only the decision-relevant inference problem, not necessarily the entire hidden state. Apply selectively across scientific, engineering, diagnostic, and decision tasks. This is an optional method, not a required reasoning recipe or a claim of improved model creativity.

## Conditional method
1. Specify the **target** (value, sign, decision ordering, fault category, guarantee), allowed states, observations, physical/operational constraints, and uncertainty. Prefer a direct answer if one already follows.
2. Construct the compatible set `C(data)` and check it is nonempty. An empty set indicates inconsistent data/assumptions, not vacuous identification.
3. Evaluate the target over **the same compatible states**. For actions `a,b`, check `inf_{s in C} [U(a,s)-U(b,s)] > 0` for a uniform strict preference margin. For pointwise strict preference require the difference to be positive in every compatible state; its infimum need not be positive. Do **not** subtract unrelated marginal interval extrema if the latent variables are shared. Do not assume that disturbances are shared when the setting does not justify it.
4. If the target remains ambiguous, provide admissible alternatives that agree on observations but disagree on the target. Offer a feasible discriminating measurement only if it can change the decision; a new sensor, experiment or test is not compulsory.
5. Check feasibility, observational error, systematic bias, physical preparation, temporal availability and model class as required by the actual claim. Exact identifiability does not imply stable noisy estimation or achievable interventions.
For a decision due at time t, restrict observations to what the actor can actually use before acting, including availability and processing latency. An observation that identifies the target after the deadline does not resolve the earlier decision. Compare policies on justified common exogenous worlds with policy-specific endogenous histories; never subtract losses from unrelated worlds or grant a policy hidden-state access. For a timed example see [decision-time sufficiency](references/decision-time-sufficiency-w4h.md).

6. Return the supported target/certificate, witness or bounded ambiguity, the limiting assumption, and one useful next observation if needed. **Abstain** from a universal claim when no certificate exists.

## Optional invariant-first inference

When unresolved individual states share an aggregate, balance law, version assignment or other constraint, check whether the target is an invariant, sharp bound or common feasible action before reconstructing every state. Separate unknown individual labels from identified collective facts. Compare actions within the same jointly compatible histories, and keep alternative source assumptions explicit; an empty intersection is an inconsistency, not a certificate. For exact count-balance identities, multiclass bounds, and examples that defeat marginal reasoning, use [joint-history invariants](references/joint-history-invariants.md). Route evidence-conditioned method learning to `feedback-to-method-memory`, and actual additional-observation design to the appropriate observability workflow only when needed. Do not infer cause or remedial efficacy from a discrepancy.

## Optional aggregate-constrained inference

When one measured aggregate couples box-bounded continuous latent variables, directly bound the affine target on the box intersected with its justified measurement band. Do not treat the component ranges as independently attainable after conditioning, or use unrestricted row-space failure to rule out identification on a constrained fiber. Use [aggregate target certificates](references/aggregate-target-certificates.md) for exact attained endpoints, signed dual bounds, and a decision-specific precision threshold. Empty feasibility is inconsistency; a bound on an action contrast is not recovery of the entire state. Additional observations or intervention design remain optional and separately scoped.

## Optional exact tools
Use the scripts only for a matching formal representation; never pretend that a toy enumeration validates a real domain model:

- `scripts/affine_decision.py --input input.json`: exact rational robust preference for affine alternatives over **rectangular** shared-variable bounds; different variable IDs mean independent uncertainty. See [affine contract](references/affine-contract.md).
- `scripts/finite_target.py --input input.json`: target-equivalent finite models and smallest **fixed** subset of supplied categorical measurements (within limits). See [finite contract](references/finite-contract.md).
- `scripts/aggregate_target.py --input input.json`: exact sharp scalar affine target (including a paired action advantage) over a continuous rational box and one inclusive aggregate band; outputs endpoint states and matching dual certificates. See [aggregate target certificates](references/aggregate-target-certificates.md).
- `scripts/linear_target.py input.json`: exact linear structural identifiability if SymPy is available; no side constraints or noise. See [linear contract](references/linear-contract.md).

## Applicability and authority boundaries
A complete direct solution needs no intervention. This method is **not** a substitute for data-vintage checks, compliance decisions, release/production authorization, privacy controls, medical diagnosis, or an independent scientific referee. When a project's specialist controls or evidence chain apply, they remain authoritative; do not copy their private internals into a general skill. Do not promote a purely synthetic calculation into empirical confirmation.

For additional examples and negative-transfer cases use [boundary examples](references/boundaries-and-examples.md). For source and extraction limits use [provenance](references/provenance.md).

## Optional property of a possible winner

When identity is unresolved but a known property of the deterministic minimizer is sufficient, use [possible-winner property](references/possible-winner-property.md). A complete admitted menu and sound score intervals give a possible-winner outer cover; it is exact with independently attainable row extrema. Establish nonempty compatible worlds, preserve tie order and report singleton-property identification or scoped ambiguity. Coupled worlds need joint inference for sharpness; do not infer true labels or multiple-query joint answers from marginal intervals.

## Optional outcome-conditioned evidence frontier

When the requested output needs all minimal sufficient partial records, or revalidation across source/target revisions, use [outcome-conditioned certificates](references/outcome-conditioned-certificates.md). Preserve a nonempty admitted universe, the same joint worlds, typed outcomes, actual decision-time eligibility, and the declared target. Distinguish conditional certificate support from a globally sufficient fixed panel or an adaptive policy; retain original deletion witnesses and recheck validity and minimality separately. Prefer direct filtering or the existing finite helper when sufficient. No mandatory extra search.

## Optional common-scalar winner property
When known affine scores share one scalar, use [shared-scalar winner property](references/shared-scalar-winner-property.md) instead of interpreting the independent marginal outer cover as exact. Keep source, menu, label, tie and domain semantics. For a repeated interval workload consume a separately verified Algorithmic Design & Complexity frontier if available; otherwise solve the exact pairwise inequalities directly. Preserve the direct route and never assume the cross-Skill helper is installed. A singleton known property over a sound nonempty outer cover identifies only the declared property, not a true label, actual feasibility or causal event.

## Optional aggregate-conditioned shared-child conjunction
When complete child identities share a fiber and the target is a signed conjunction on the same child, use [fiber conjunction evidence](references/fiber-conjunction.md) if exact parent existential/count bands and partial atom masks are admitted. Under independent column completions, exact Hall deficiency bounds the minimum match count, even when no named child is guaranteed. Use the common-mask direct formula or ordinary postings when sufficient; the helper caps subset enumeration at 12 literals. Preserve joint constraints, row/evaluator binding and distinction between rowwise possible witnesses and simultaneous matches. No generic FEK/COC replacement, acquisition, or semantic proof claim.

## Optional separator-preserving relational composition

When several admitted finite evidence tables constrain overlapping variables and the target is an additive integer score, join the constraints on the actual shared identities before projecting onto the target. If the source bags admit a tree in which every variable occurs on a connected subtree, summarize each subtree **conditional on its entire shared separator**, retaining extremal witnesses and feasible completion counts. Use [join-tree target composition](references/joint-history-invariants.md#separator-preserving-relational-composition) and `python -B scripts/join_tree_target.py --input input.json`. The helper validates the supplied tree and computes sharp endpoints and exact assignment counts for the declared complete relations; it does not search for a decomposition, infer missing rows, validate source semantics, or establish statistical independence or frequencies. A cyclic/nonconforming arrangement requires a different exact solver or a justified larger bag decomposition. Direct joint filtering remains preferable for small cases. Use Source Mining & Transfer for extraction and review of the actual cross-source bridge, not to repeat this numerical inference.

## Optional cyclic relational target support

When complete finite relations overlap in a cyclic or otherwise non-tree arrangement, or attainable target values have consequential gaps between extrema, use [cyclic target support](references/cyclic-target-support.md) and `python -B scripts/cyclic_target_support.py --input examples/cyclic-target-support.json`. Eliminate variables from the joint relation with sparse separator messages indexed by the full retained variables and additive integer score; sum disjoint completions and multiply only compatible factored completions. Return the exact set of attainable scores, count and attaining assignment per score, sharp extrema, or a scoped inconsistency. The min-fill order is a heuristic, not a proved optimal decomposition. A resource limit is unresolved, never inconsistency. Prefer the existing join-tree bounds when a valid tree is supplied and only extrema/counts matter, or direct Cartesian filtering for small cases. Counts measure declared compatible assignments, not probabilities, independent evidence, real frequencies, or authority; missing observational records are not complete constraint relations.

## Composes with

Hand off remaining ambiguity to `fsdp-observability-design` (measurement that separates compatible alternatives), then `scientific-experiment-architect` (full protocol) or `robust-intervention-designer` (decision under failure). Consume: identifiable target bounds and witnesses. Return: what is settled, what remains ambiguous, and which measurement would settle it.
