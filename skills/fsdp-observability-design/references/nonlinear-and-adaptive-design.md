# Nonlinear targets, joint uncertainty and adaptive observation trees

These are selectable mathematical operations. They extend the exact fixed-subset and linear helpers; they do not replace them, establish field feasibility, or demonstrate improved model cognition. Use a direct derivation whenever sufficient.

## 1. Nonlinear target identification and stability

Let X include the states, shared nuisance, preparation restrictions and allowed observation laws. For a deterministic nonlinear F:X→Y and target T:X→Z, the following are equivalent: T is constant on each nonempty fiber of F; there exists a set-theoretic decoder g:F(X)→Z with T=g∘F. The proof defines g(y) using any x with F(x)=y; fiber constancy makes the choice irrelevant. A pair with the same F and different T obstructs such a decoder. For a particular y restrict to its nonempty fiber. This establishes a well-defined target relation, not an efficient, continuous, measurable (without additional hypotheses) or physically implementable decoder.

Use exact symmetries, elimination, invariant quantities or constrained optimization instead of assuming injectivity. On a regular smooth fiber, target derivatives must vanish along its tangent if T is constant there. A derivative test is local; disconnected fibers may have different targets. For example F(x)=x² on [-2,2] has nonzero derivative away from zero yet F(1)=F(-1)=1. The target x is ambiguous there; |x| and x² are globally identified. Conversely F(x)=x³ is injective on R despite a singular derivative at zero. Its inverse is not Lipschitz in any neighborhood of zero: |g(h³)-g(0)|/|h³|=1/h². Do not equate exact global identification with a stable numerical inverse.

### Joint nonlinear calibration construction

Suppose three observations are y1=gθ+b, y2=gθ²+b, y3=b, with the same positive gain g and offset b, a dimensionless θ, and compatible data. Then d1=y1−y3=gθ and d2=y2−y3=gθ². If d1≠0, θ=d2/d1. If d1=0, positivity of g implies θ=0 (and d2 must be zero). The gain is unresolved at θ=0, yet the target is identified. For nonzero θ the compatible class may impose further restrictions on g; check them. If the three observations use different gains or offsets, this identity is not valid without a new relation. Treat this as an illustrative nonlinear observation design, not a claim about an actual sensor or a first-in-literature result.

For measurements yhat_i with |yhat_i−yi|≤ε, let dhat_j=yhat_j−yhat_3 and r=dhat_2/dhat_1. If |dhat_1|>2ε, every compatible world has a nonzero denominator and

    |θ−r| ≤ 2ε(1+|r|)/(|dhat_1|−2ε).

Proof: |dhat_j−dj|≤2ε, d2=θd1, dhat_2=r*dhat_1; hence |θ−r|=|d2−r*d1|/|d1|, and use the triangle and reverse-triangle inequalities. This is a sound outer bound, not generally sharp. The two differenced errors share the same reference error; if sharper bounds matter, use their actual joint set. If the denominator lower bound is zero, do not claim this formula is useful or that no other estimator is possible. A certified θ interval excluding a decision boundary may suffice even when exact θ is not recoverable.

## 2. Joint possible observations and decision margins

For a world w and a fixed admissible design D, let O_D(w) contain all jointly allowed reported observations under the actual nuisance/error history. For exact worst-case classification, require O_D(w)∩O_D(v)=∅ whenever the relevant target labels differ. This is necessary and sufficient for a set-theoretic classifier on the union of the possible-observation sets. It does not itself establish computability, robustness to a larger disturbance class or sensor implementation.

Given observed d, construct C(d)={w:d∈O_D(w)}. Empty means inconsistency. For a threshold test or comparison of fixed actions, define a common-world margin m(w), e.g. U(A,w)−U(B,w). A verified lower bound strictly above zero certifies uniform strict preference for A. All m(w)>0 may imply pointwise strict preference even when inf m=0. A sound outer interval straddling zero is not necessarily evidence of ambiguity; to refute robust preference give a compatible nonpositive witness, and to demonstrate opposing strict preferences give both signs. Keep loss, utility, units and tie convention explicit. Do not manufacture probabilities from set coverage.

Example: the admissible pairs (x,y)={(0,0),(1,1)} and {(0,1),(1,0)} have identical marginal ranges but opposite equality properties. Combining their marginals as an exact product would lose the distinction. In sequential measurement, use the same gain, offset, mechanism and disturbances wherever the model requires them to be shared. If a calibration or experiment changes the system, derive policy/history-conditioned observations rather than intersecting incompatible fixed-state fibers.

## 3. Exact finite adaptive design

### Model and objective

World w is fixed for the entire observation episode. Include any static shared nuisance in the world ID; do not silently reset it across measurements. The supplied worlds are the initially compatible set, not an automatically complete description of reality. Each offered measurement m is deterministic, passive, one-use, and serial, with a known outcome on each eligible world, a nonnegative integer ready time r_m, and a positive integer duration δ_m including acquisition, processing and publication to the decision maker. Ineligible outcomes are deliberately omitted. No measurement changes the world, unlocks hardware other than by resolving a pre-existing eligibility ambiguity, has history-dependent durations, or produces a time-dependent outcome. There is no extra setup or switching penalty unless encoded in the model; arbitrary schedule constraints are not handled. Waiting is allowed and costs only elapsed time. All times use a common declared unit and clock. Deadline D is inclusive. At each node all still-compatible worlds must be eligible for the chosen measurement, and its outcome becomes available at t'=max(t,r_m)+δ_m≤D. No observation of infeasibility is permitted as a free side channel.

Define V(C,R,t), where C is a nonempty compatible subset, R the unused measurements and t current time, as the minimum worst-case additional measurement count of a guaranteeing tree before D. Set V=0 when target labels agree. Otherwise use

    V(C,R,t) = min over legal m in R [1 + max over nonempty outcomes y V(C_y, R\{m}, t')].

The minimum of an empty set is +∞; any infinite child makes that candidate infeasible. C_y is the subset producing y under m. Legality is exactly eligibility across C and the timing inequality above. Since every step removes a measurement, induction on |R| proves the recurrence: any guaranteeing tree has one legal root and a guaranteeing subtree for each possible outcome; choosing minimizers and assembling their trees gives the converse. Earliest legal start is without loss for this declared class because outcomes/eligibility are static, later starts cannot improve any deadline, and waiting is allowed. A constant-outcome measurement can be removed without weakening eligibility or future readiness; it consumes time and yields no new information. These simplifications cease to hold for state-changing or history-dependent experiments.

No result is an impossibility proof outside the declared world, measurement and timing class. If search is truncated, the status is SEARCH_LIMIT, not IMPOSSIBLE. If only one branch is feasible, no universal guarantee exists for that tree. A particular observation may still yield a valid target or interval. The minimum count is a scientific design objective for this explicit model; it is not financial prioritization.

### Worked example: a selector creates an adaptive advantage

Let worlds (g,a,b) range over all eight binary triples. The target is a if g=0 and b if g=1. Three offered measurements G,A,B return g,a,b respectively. With all measurements jointly feasible and no binding deadline, every fixed subset of size two fails: G,A cannot resolve b at g=1; G,B cannot resolve a at g=0; A,B cannot resolve the selector when a≠b. Thus the fixed minimum is 3. No single measurement always identifies the target, so an adaptive minimum is at least 2. Observe G, then observe A if g=0 or B if g=1; both branches identify the target in 2 measurements. This proves the adaptive minimum 2. The benefit is conditional on this measurement vocabulary, not a universal property of adaptive design.

If A is eligible only when g=0 and B only when g=1, the same tree remains feasible even though a common fixed set containing either A or B is not initially executable for all worlds. This is a different eligibility contract; do not misuse the fixed-subset helper to prove its feasibility. If every measurement takes one tick, start=0 and deadline=2, the tree works exactly at the deadline. If B is not ready until t=2, the g=1 branch would finish at t=3, so no guaranteeing tree exists by t=2 with these offered actions. Extend the deadline to 3 or provide a different feasible channel as a new design contract.

### Helper contract

Run `python scripts/adaptive_target_design.py --input case.json` from the Skill directory. Example (simplified branch-restricted selector; four worlds):

```json
{
  "models": [
    {"id": "L0", "target": 0}, {"id": "L1", "target": 1},
    {"id": "R0", "target": 0}, {"id": "R1", "target": 1}
  ],
  "measurements": {
    "gate": {"outcomes": {"L0": "L", "L1": "L", "R0": "R", "R1": "R"}, "duration": 1},
    "left": {"outcomes": {"L0": 0, "L1": 1}, "duration": 1},
    "right": {"outcomes": {"R0": 0, "R1": 1}, "duration": 1, "ready_at": 1}
  },
  "start_time": 0,
  "deadline": 2
}
```

All four root keys are required. A model contains exactly a unique nonempty string id and a target atom. Outcome/target atoms are nonempty strings, integers or booleans; equality is type-sensitive as in the preserved finite helper. No numeric or probabilistic semantics are inferred from labels. Canonicalize equivalent target labels deliberately. Each measurement has an outcomes object mapping eligible model IDs to deterministic atoms, positive integer duration, optional nonnegative integer ready_at default 0. A missing outcome is an explicit ineligibility declaration, never a missing reading imputed as impossible. If eligibility is unknown, do not run this contract as though it were complete. Start/deadline are nonnegative integers and deadline≥start. Existing measurements must already be reflected in the supplied compatible model list, start time, and remaining measurement set. Empty model list is inconsistent, not a target guarantee. Invalid input and duplicate JSON keys return INPUT_ERROR on stderr (exit 2); analyzed statuses print JSON (exit 0).

For ambiguous inputs the bounded exhaustive dynamic program handles at most 64 models, 12 measurements and 50,000 visited memoized states. It returns one minimum worst-case-count tree, not all optimal trees or the minimum expected count/finish time. The node contains measurement, start_time, available_at and outcome-labeled branches. A leaf reports compatible_models, target and decision_time. TARGET_IDENTIFIED gives a zero-count leaf; INCONSISTENT_DATA gives no target; MINIMUM_FOUND gives a tree and minimum_worst_count; IMPOSSIBLE_IN_DECLARED_CLASS means the search proved no such tree in the supplied static class; SEARCH_LIMIT means unresolved. Revalidate returned tree against the source observation model and all admissible worlds. An earlier result availability may matter even if the ultimate target value is identical.

### Scope beyond the helper

If measurements change the state or reveal random outputs, use compatible histories under the actual transition and observation relation, not static model IDs and a fixed outcome column. For a universal guarantee preserve every reachable outcome, joint error dependence, information at each action, common resource use and nonanticipation. For stochastic design specify a probability law, sampling/dependence and the intended error guarantee. Do not use exact tree depth as a substitute for a sample-complexity, safety or field validation result. Where the question becomes physical action/control synthesis, robust-intervention-designer is the distinct owner. Where noise, preparation or instrumentation remains unestablished, give a conditional scientific construction; real-world admission is separate.
