# Finite effort policy: conditional mathematical contract

## Table of contents
- Model and applicability
- Exact recurrence and proof
- Non-greedy examples and subtle threshold issue
- Local tool schema and trace replay
- Boundaries and verification

## Model and applicability

This is a finite, deterministic, partially observed **work-state** planning problem. It specializes ordinary robust adaptive policy synthesis to competing intellectual operations. Do not claim a new general optimal-control theorem. Unlike a source-selection model, an operation may change an intermediate construction, create a prerequisite, remove a defect or make a later action available. Use the model only if the relevant states, transitions, outcome distinctions and acceptance classes can be responsibly declared. Otherwise use direct qualitative reasoning or the appropriate specialist. A toy modeled outcome is not an observed theorem, experiment, tool result or agent capability.

Let S be a finite state set. A nonempty B subset S is the current set of compatible states, including any latent distinction affecting success or future transitions. State must contain all history-dependent information needed by the transition and acceptance rules; if history matters, augment it. A declared operation a has a positive integer effort c(a), a partial deterministic map T(s,a)=(s',o), and an observation label o. Missing transitions mean the operation is unavailable in that state **in the declared model**. An operation is admitted at B only if it is declared at every s in B and its cost fits the remaining bound b. All externally applicable authority and safety checks remain outside and prior to this model. Deterministic maps can represent uncertainty through distinct initial states carrying different hidden conditions; arbitrary dynamic stochastic disturbances are not directly modeled. Do not omit plausible adverse outcomes to make a policy work.

A terminal decision d has a nonnegative integer rank r(s,d) where it is admitted. A terminal decision is available only when declared for every state in B. A common partial/conditional answer can be a legitimate terminal only if explicitly included. Ranks are an ordinal acceptance hierarchy justified by the task, not guessed utility, confidence, a universal quality score, or an aggregation of incomparable scientific objectives. Rank 2 means preferred to rank 1, not twice as valuable. Effort units and bound are explicit model inputs, such as the number of defined observations or construction opportunities, not hidden tokens or monetary costs. If scientific objectives are incomparable, keep separate models or a vector-valued qualitative comparison. Do not impose a cost-based stop on FSDP or override a user's open-invention objective.

A policy is nonanticipative: at B it can choose a common terminal decision or one admitted operation, then branch only on the actually observed label. Following operation a and observation o, the compatible successor set is

`B_(a,o) = { s' : s in B, T(s,a) = (s',o) }`.

Only nonempty successor sets are considered. Identical successor states can be merged because the declared state contains all relevant future information. An observation must not reveal more than the actual operation supplies. Across all compatible initial states, maximize worst terminal rank subject to the declared effort bound. Among policies achieving that guarantee, minimize worst total effort. Preserve tied first choices; lexicographic identifier order is only a reproducible witness choice, not a preference about actual methods.

## Exact recurrence and proof

For fixed threshold q define C_q(B,b) as the least worst-path additional effort of an admissible finite policy guaranteeing every terminal rank >= q within b. Infinity means no such policy in the declared model. If a common terminal d satisfies r(s,d)>=q for all s in B, C_q=0. Otherwise:

`C_q(B,b) = min_a [ c(a) + max_{o:B_(a,o) nonempty} C_q(B_(a,o), b-c(a)) ]`,

where the minimum ranges over jointly admitted operations with c(a)<=b; an empty minimum or an infeasible child is infinity. At budget 0 the only possibility is a qualifying terminal. Compute C_q for attainable terminal ranks in descending order; the first finite result is the highest guaranteed rank and its least worst-path effort.

**Proof by induction on b.** At b=0, positive operation costs exclude every operation, so the common-terminal rule is exact. For b>0, any feasible policy either terminates with the required rank or starts with one jointly admitted operation. Its possible observations partition compatible transitions. Each child must achieve q and fit the remaining bound; by the inductive hypothesis no child can cost less in the worst case than its C_q. Thus the recurrence lower-bounds the first operation's total worst cost. Conversely, concatenate an operation with the minimizing feasible policy for each nonempty observed branch. The resulting policy is nonanticipative, achieves q for every compatible state and costs exactly the computed worst amount. A minimum over the finite admitted choices is attained whenever feasible. Descending threshold search establishes the lexicographic objective. The result is conditional on the supplied model being faithful and sufficiently complete. No claim about true unknown scenarios, natural language quality, external permissions or measured model improvement follows.

**Complexity.** At most (b+1)*(2^|S|-1)*|Q| threshold subproblems, with a finite operation/transition scan at each. This bound can be exponential. The implementation memoizes, uses bounded input and subproblem/witness caps, and reports incomplete comparison rather than declaring infeasibility when a cap is reached. Use the helper for small illustrative cases only.

## Non-greedy examples and subtle threshold issue

1. **Complementary operations** (`examples/complementary-operations.json`). At start, a finite enumeration immediately enables rank 1; preparing an invariant enables only rank 0 at that point. With a two-operation bound, preparation followed by a general proof gives rank 2. Choosing the best immediate rank (enumeration) leaves insufficient effort for both preparation and proof, yielding rank 1. This is an explicit witness against universally greedy selection by immediate progress. Real proofs still require derivation and a valid lifting argument.

2. **Adaptive repair** (`examples/adaptive-repair.json`). A diagnostic is necessary before either repair is available. It distinguishes L and R. The matching repair succeeds, the other does nothing, both return the same attempt-recorded label. With a three-operation bound, the best adaptive policy performs diagnosis and the matching repair (two operations, rank 2 in both worlds). Any fixed sequence that succeeds in both must include diagnosis plus both repairs (three operations). The fixed comparator may choose a terminal action from the observed history, but cannot change its operation sequence or stop early on one branch. With bound two, adaptive reaches rank 2 while no fixed sequence reaches a common complete result. This is a conditional separation of adaptive and fixed intellectual effort, not a claim that real bug diagnoses are exact or that all actual repair attempts are harmless.

3. **Global threshold subtlety.** Suppose a diagnostic costs 1 and reveals L or R. Both allow a rank-1 terminal immediately. In L only, spending 2 more units yields rank 2; R cannot exceed rank 1. A policy that optimizes each child independently for its highest rank spends 3 in the worst case yet guarantees only rank 1. The globally optimal policy at the root guarantees rank 1 at cost 1. The fixed-threshold recurrence avoids this error. Do not overwork an already sufficient branch merely because a higher local score is possible; if the user has an additional objective, represent it separately rather than treating it as redundant.

## Local tool schema and trace replay

Run from the Skill folder:

```
python -B scripts/effort_policy.py examples/adaptive-repair.json
python -B scripts/effort_policy.py examples/complementary-operations.json
python -B scripts/effort_policy.py examples/adaptive-repair.json --trace examples/observed-L.json
```

JSON model fields (all required, no extras):

- `schema_version`: integer 1; `model_id`: nonblank identity; `target`: explicit target and interpretation of rank/effort.
- `budget`: integer 0..12, `initial`: distinct existing state IDs, nonempty.
- `operations`: operation IDs mapped to positive integer costs 1..12, at most 12 operations.
- `states`: 1..24 named states. Each has exactly `transitions` and `terminals`. Transitions map a declared operation ID to `{ "next": "state-ID", "observation": "observed-label" }`. Terminals map disjoint terminal IDs to integers 0..100; 1..16 distinct terminal IDs across the model. An individual state can have no terminal or no transitions. IDs/observation labels are nonblank text <=128 characters. The target is at most 4,000 characters.
- Strict JSON, duplicate keys and nonfinite constants rejected; input read capped at 1 MiB. Booleans are not integer costs/ranks.

The optional trace is an object with exactly `schema_version:1`, `model_id`, `model_sha256`, `steps`. The SHA-256 is over canonical sorted compact ASCII JSON of the exact validated model (including budget and target); read it from the solver result. `steps` is an ordered list of `{ "operation": "...", "observation": "..." }` pairs. Only insert observed operations and labels using actual receipts. The digest prevents accidental replay across a changed declared model; it does not authenticate an observation. A new evidence model needs explicit re-binding/reconstruction, not blind copying of an old trace. No historical events are automatically retrieved. The solver replays from the initial belief and subtracts actual declared operation effort, then computes a new plan. An absent edge, observation or trace binding returns `OUTSIDE_DECLARED_MODEL`; revise the model using evidence rather than reinterpret the observation to fit it.

Output includes model identity/digest, compatible states, remaining effort, scope, `guaranteed_rank`, `worst_additional_effort` and a policy tree with equal-optimal first choices. The tree is an advisory plan, not execution. Exit 0 = policy found in model; 1 = no common terminal policy in declared bound, outside model, or incomplete limit (inspect status); 2 = invalid input. The helper writes only JSON to stdout, opens only explicitly specified files for reading, and performs no network/tool actions.

## Verification and limits

The tests compare the threshold recurrence with a separate exhaustive enumeration of attainable (worst rank, worst effort) pairs, and simulate each returned policy against each declared compatible state. The random test is a seeded bounded synthetic comparison, not an LLM simulation. Other tests cover preparatory operations, adaptive vs fixed comparator, no common terminal, equal observations, revising an actual trace, stale model, missing edges, ties, rank/effort subtlety, invalid inputs and resource caps. These validate the declared mechanism; no claim of global novelty, real task savings, hidden reasoning control, successful Skill activation or correctness outside the explicit model.
