# Joint-record decision design (I09 transfer, v2.11)

Use only when a consequential fixed observation design must make at least one acceptable action available in every compatible fiber. If an already known invariant or direct observation suffices, answer directly. This extends the fixed finite design capability; it is not a new supervisor or an automatic retrieval policy.

## Exact model and certificate

Let W be a nonempty finite world set and A a finite nonempty action universe. Each world w supplies B(w), the subset of A satisfying the actual declared target in that world (possibly empty), and a nonempty set R(w) of jointly possible complete records (base, feature_1, ..., feature_m). Do not construct R(w) as a Cartesian product of marginal sets unless that product is justified. For a selected fixed set S of features, form a fiber for each reachable projected record; its compatible worlds are those having at least one record with that projection. A design is sufficient precisely when every nonempty fiber has a nonempty intersection of B(w). For a specific already-observed base, condition the worlds AND records to that base before solving, retaining only worlds with nonempty restricted records; an empty compatible model is inconsistency, not success.

A conflict core C is an inclusion-minimal nonempty set of worlds with empty intersection of B(w). Its size is at most |A|: in a minimal core of size greater than one, removing each world leaves an action accepted by the other worlds but not that world; these witness actions must be distinct. A singleton core is possible when B(w) is empty. For each core choose one actual record per world, with a common base value. Let D be the feature coordinates on which those records are not all equal. Then a fixed design S is sufficient if and only if S intersects every such D. An empty D refutes sufficiency of all offered fixed designs. Necessity: missing D leaves the same projected record and incompatible acceptable actions. Sufficiency: any bad fiber contains a minimal conflict core with one jointly attainable record per world matching that fiber; the selected coordinates avoid its D, contradicting the hitting condition. Drop a superset constraint only when a retained subset implies it; retain a concrete witness for each minimal mask. The theorem does not infer full world coverage or guarantee the physical availability of the observations.

## Run the optional helper

From the skill root: `python -B scripts/alias_design.py examples/joint-record-parity.json` (Python 3.10+, standard library).

Input JSON object:
- `actions`: nonempty distinct nonempty string labels; bind them to the actual outcome/permission criterion, not assumed permissions.
- `features`: distinct nonempty string labels of fixed jointly eligible passive checks in order; may be empty.
- `worlds`: nonempty array of objects with unique nonempty string `id`, `acceptable_actions` (distinct subset of actions, possibly empty), and `records` (nonempty array of complete string arrays `[base, feature0, ...]`). Encode meaningful source identities, units and versions; do not merge unequal values by naming them alike.

Output: `FIXED_DESIGN_FOUND` with `minimum_fixed_count` and all `optimal_fixed_sets`, or `NO_FIXED_DESIGN_IN_DECLARED_CLASS` with null minimum and no sets. Both are completed classifications (exit 0). `constraints` contains minimal distinguishing feature sets, world IDs, actual complete records and acceptable actions. Preserve the input for replay; omitted supersets are not independently retained. Count 0 is valid when every existing base fiber already has a common acceptable action. An empty distinguishing-feature list is a genuine obstruction in the declared model, including when an identified world has no acceptable action.

`SEARCH_LIMIT` (exit 2) is unresolved, not impossibility; `INVALID_INPUT` (exit 2) is a distinct malformed-input status. Limits: 8 actions, 12 worlds, 12 features, 32 distinct records per world, 200,000 enumerated joint tuples. No network or mutation. The design is global over all supplied base values unless conditioned as above. No automatic action or retrieval is performed. A minimum count is a property of the supplied model, not a claim about reasoning effort or cost.

## Worked distinctions and adverse cases

- Parity example: even world has (00,11), odd world has (01,10), with the same base and disjoint actions. Every individual feature marginal matches; the pair distinguishes the world. Minimum 2. Replacing the joint sets by independent marginal products destroys the real distinction.
- Three worlds with acceptable actions {a,b}, {b,c}, {a,c} and the same base: all pairs intersect but the triple does not. A common action requires breaking the actual joint triple alias. Conversely pairwise overlap of possible observations is not a joint triple overlap.
- If all worlds accept a recovery action, a common-action target may be resolved without identifying the exact direct return. Never report that recovery action as completion of a direct-return requirement.
- A future observation, unavailable observation, state-changing query, independent marginal approximation, or a false assumption of complete worlds can invalidate the design. Use other existing specialist operations for those cases. Do not claim a finite fixed design is an adaptive optimum. For the 16-world unconditioned example in the shared-history reference, use direct derivation or a larger separately justified solver; do not silently truncate to this tool's 12-world bound.

## Transfer and evidence boundary

When transferring an obstruction across tasks, lift the source conflict into admissible target worlds; require a shared target observation and empty target acceptable-action intersection. If using a source action decoder to establish the latter, it must be common to the alias group and map each target acceptable action into its respective source acceptable set. A target observation that distinguishes the lifted worlds, a new common action, or infeasible lifted preparation defeats the transfer. This is a sufficient witness transport, not a proof that every target obstruction arises from that source.

Source: CAU-06C_I09_CERTIFIED_ALIAS_TRANSFER_20261128, `RESEARCH_RESULT_EN.md` and `TOOL_CONTRACT_EN.md`; helper and parity example copied unchanged from the verified archive. Local integration tests compare against direct fiber construction. No claim of novel mathematical priority, live GPT improvement, native installation, or field validation. Treat the transferable operation as an optional existing-owner capability; no model comparison or external review is required for ordinary mathematical reuse.
