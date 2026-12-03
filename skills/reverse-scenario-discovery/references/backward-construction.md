# Backward construction patterns and examples

These are analytic illustrations and design methods, not evidence of Skill effectiveness or empirical mechanisms.

## 1. Backward sets with forward witnesses

For a deterministic finite-horizon transition x_{t+1}=F_t(x_t,u_t,d_t;theta), declare initial and terminal constraints, action class, disturbance path and parameter domain. Let B_H be the target terminal set. A predecessor set can be constructed from states for which an admissible transition reaches B_{t+1}. Carry theta and any relevant remaining resource or history into the predecessor representation. Enforce the same theta across the entire witness if it is a persistent parameter.

For a fixed policy pi, require u_t=pi_t(I_t) for the actual information history I_t. For existential controls, a backward witness gives at least one allowed sequence under its declared world, not a robust policy. A feasible trajectory for each world may rely on different clairvoyant actions. If several histories must arise from a common policy, impose shared decisions at indistinguishable actor histories. Under partial observation or non-Markovian constraints, augment the state with compatible history or other sufficient memory; a one-step preimage on the observed state alone can be unsound.

If only an outer transition relation is available, backward exclusion on a justified outer reachability set can prove nonexistence, but a path in that outer set need not be feasible. A path validated against the actual declared forward equations is an inner witness. Record whether the returned family is exact, inner, outer or of unknown coverage, and for which model, horizon and policy. If the target is an event occurring at any time, represent that temporal event rather than silently substitute a terminal-only target.

## 2. Persistent latent parameter: a counterexample to local stitching

Let x_0=0 and x_{t+1}=x_t+theta for t=0,1, with one fixed theta in {-1,1}. The possible terminal states are -2 and 2. Terminal x_2=0 is impossible: it would require theta to change sign. Each single-step increment -1 or +1 is locally possible, but concatenating independently chosen increments makes an invalid joint history. Carry the parameter in the preimage state, or maintain its compatibility relation across time.

The same issue appears in shared resource constraints, equipment identities, a single fault mechanism, a persistent customer type, a shared economic shock and multiple observations with common error. A backward set can be exact after projection yet lose the relation needed for stitching. Recover the joint relation before constructing a witness.

## 3. Construct distinct routes to a resource shortage

Consider a synthetic two-period stock model. Initial stock is 4. At each step, a_t and b_t are nonnegative integers representing a supply reduction and a consumption increase, with a_t+b_t<=2. The stock evolves as x_{t+1}=x_t-a_t-b_t. The target is x_2<=0.

The total decrease must be at least 4 and each decrease is at most 2; therefore the only possible stock path is 4,2,0 and both steps must satisfy a_t+b_t=2. Several distinct mechanisms are forward feasible: repeated supply loss (a,b)=(2,0), repeated demand surge (0,2), or a mixed reduction (1,1) in each period. Switching between these is allowed unless a persistence condition is introduced. Thus an early stock observation x_1=2 is necessary under this target and model, but does not discriminate supply from demand. Observing the first-period a_0 distinguishes first-period mechanisms but not the future route without further assumptions.

A conditional prevention question follows: could an admissible intervention reduce the maximum per-period combined depletion to 1, or supply at least one extra unit before the second period? Under a suitably updated model, either could exclude zero terminal stock. Constructing and validating an intervention is a separate operation; the historical stock paths do not establish real-world availability or effectiveness.

## 4. Distinguish necessity, sufficiency and minimality

A precursor predicate P is necessary for target E within a declared trajectory set if every trajectory reaching E has P. It is sufficient if every admissible trajectory in the specified comparison domain with P reaches E. Existence of a trajectory satisfying P and E proves only compatibility. Absence of a precursor in a sampled family proves neither necessity nor impossibility. For a minimal combination, state the ordering (inclusion, magnitude, duration or another actual criterion), admissible alternatives and whether the search or proof is complete. Do not equate minimality of one route with minimality over all routes.

An early indicator may exclude a route, distinguish route families or bound a target without identifying the complete mechanism. Define its available time, measurement uncertainty and relevant comparison family. If all candidate routes share the same observable prefix, a valid discriminating observation or prevention method may require a changed sensing or intervention design.

## 5. Alternatives and transfer

When many histories reach the same outcome, preserve distinct mechanism families and the constraints common to them. When the target is unreachable, identify the specific condition that excludes it and, when useful, develop a lawful changed model in which it is reachable. Do not report the changed-model result as a result of the original model. Provide a downstream consumer with a forward witness or sound bound, the actual common-world identities, regime, action class, timing and coverage only to the extent needed by its target. If a historical cause or event probability is requested, use the relevant actual evidence or explicitly state why the scenarios alone cannot establish it.

## 6. Derive a detectable precursor window from the event (optional)

Use when an early warning must arrive with a useful lead time, rather than merely correlate with eventual failure. Work backward from a first crossing or target event through the actual admissible dynamics. Derive a precursor condition that persists over a sufficiently long **observable** window on every event-producing history. Then map it through measurement error, sample availability, processing/delivery delay and missed observations. Compare with a separately declared benign class. A required precursor is not necessarily sufficient for an event, and a threshold or a fitted trend is not an event forecast. A quiet notification stream is not an actual negative reading; obtain a measurement or prove a current bound from a previous measurement and the transition law.

### Exact scalar construction

Let a continuous scalar x first reach B at time T, with x(t2)-x(t1) <= v*(t2-t1) for all relevant t1<=t2<=T, v>0. This upper growth bound does not require monotonic growth or an exact slope estimate. Require a delivered warning by T-L, L>=0. Each sample at s produces y=x(s)+e with |e|<=epsilon and is delivered within D>=0, with no loss. The sampling contract ensures a sample in every closed interval of length h>0 during the necessary pre-event history; monitoring must already cover [T-L-D-h,T-L-D]. A fixed rule alerts when y>=theta. Distinguish benign sample states x<=S<B (not all trajectories that eventually avoid failure).

Work backward: x(T)=B gives x(s)>=B-v*(T-s). A sample in the specified interval therefore has y>=B-v*(L+D+h)-epsilon, and its alert arrives by T-L. Suppressing every alert generated by a benign sample requires theta>S+epsilon. Thus a sufficient threshold range is

    S+epsilon < theta <= B-v*(L+D+h)-epsilon.

For the full class admitting the constant benign history x=S, constant maximal-rate approach x(t)=B-v*(T-t), arbitrary periodic phase of period h, both extreme errors and delay D, this range is also necessary for this fixed, inclusive threshold rule. A threshold <=S+epsilon alerts on the benign history with positive extreme error. If theta exceeds the upper endpoint, take the last deadline-eligible sample at s=T-L-D-delta with delta in [0,h) arbitrarily close to h; negative extreme errors on this ramp keep it and every earlier sample below theta. Subsequent samples are too late at delay D. This is a tight limiting-phase witness, not an assertion that the supremal phase is attained. Consequently a threshold exists exactly when

    B-S > v*(L+D+h)+2*epsilon.

For a narrower trajectory/sampling class the inequality remains sufficient but need not be necessary. The design equation exposes a sensing frontier: improve cadence h, reporting D, error epsilon, the accessible precursor gap B-S, or the justified growth bound v. For a fixed lead requirement, h < (B-S-2*epsilon)/v-L-D, with h positive. Equality fails for this inclusive rule. Do not turn a tighter but unjustified estimated rate into a guarantee.

A separate useful consequence: if an actual reported sample at s has y<theta, then x(s)<theta+epsilon, and x(t)<theta+epsilon+v*(t-s) on the stated pre-event model. If a crossing occurs after s, it cannot occur at any t with theta+epsilon+v*(t-s)<=B. This can define a conditional next-check deadline after accounting for acquisition/reporting time; it does not certify safety past the bound. Use the actual acquisition time, not notification time. A system may alert without ever reaching B (e.g. the state subsequently falls); absence of a future event after intervention does not by itself refute the warning. This theorem is not a prediction of inevitability or a clinical, flood or operational safety guarantee.

Example in abstract stock units: B=100, S=70, v=2/min, epsilon=1, L=5 min, D=1 min, h=3 min. Any threshold in (71,81] satisfies the two requirements; the largest admissible gap has supremum 8 min but equality is infeasible. At h=8 the upper endpoint equals 71 and conflicts with strict benign suppression. A jump, missing sample, late delivery or unbounded reference drift can invalidate the bound. For general systems use an admitted cumulative-growth envelope or backward reachable tube, not an unverified scalar rate model. If observation histories of failure and nonfailure paths remain compatible before the deadline, construct a rival pair and seek a new sensing/actuation mechanism or report the boundary; do not claim all warning policies impossible from failure of this threshold family.

**Source inspiration, not source theorem:** Awesome AI Apps commit 147939c6022029d2ea3caf425f46539df034e372, `advance_ai_agents/clinical_early_warning_agent/early_warning/signals.py` (blob 9ec605093bc88848668090eae7acc184789171e1) uses lagged baseline and recent slope; `advance_ai_agents/proactive_oncall_agent/world.py` (blob 0c9caf23f141d087a3098a2de7e462b9da1e458e, lines 230-289) uses sampled threshold alerts and rate-based time-to-full; `runtime.py` (blob 9a8da182d000dd692e8119eeedf4f7958881ab85, lines 70-170) may skip model triage without new events while the world monitor still samples. These motivate the construction; they do not prove the assumptions or its field effectiveness. No clinical scoring law is imported. This elementary analytical result is a reusable design aid, not a claim of scientific priority or demonstrated model improvement.
