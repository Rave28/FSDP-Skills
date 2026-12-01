# Worked application constructions

Analytical and hypothetical illustrations of the reasoning operation, not experimental observations, field evaluations, market studies or proof that this Skill improves an AI model. The designs are deliberately partial: state the assumptions that must hold rather than present them as existing infrastructure.

## 1. Leakage inference to a monitoring architecture

Research mechanism: in a declared observation interval let r be a measured residual volume, L >= 0 be leakage volume, 0 <= U <= Umax be unmeasured legitimate consumption, and |e| <= eps bound the measurement error. If r = L + U + e, then a consistent record implies

    max(0, r-Umax-eps) <= L <= r+eps.

For the stated independent interval uncertainty model, these bounds are sharp when r+eps >= 0; with additional restrictions they remain outer bounds but need not be sharp. If r+eps < 0, this model is inconsistent with the observation, not evidence of no leakage. The bounds concern volume over this interval, not location, instantaneous flow rate or probability of a leak.

Useful function: certify whether leakage exceeds a chosen threshold tau >= 0, without reconstructing all consumption.

Construct an application with (a) aligned inlet/outlet and other necessary storage or flow observations from a declared control volume, (b) a measurement-processing component producing a residual in common volume units and interval identity, (c) a source of defensible interval-specific Umax and eps, (d) a bound engine, and (e) a tri-state result: L>tau certified if the lower bound exceeds tau, L<=tau certified if the upper bound is at most tau, otherwise unresolved. Invalid or missing observations produce an unavailable/inconsistent result, distinct from the three valid-data conclusions. A negative residual outside the error envelope is not a no-leak signal.

Example synthetic numbers, all in the same volume units: r=12, Umax=8, eps=1 gives [3,13]; for tau=2 the model certifies L>2. With r=8, Umax=8, eps=1 the interval [0,9] cannot decide that threshold. It is not justified to replace the lower bound with r alone. Correlated nuisance and measurement errors require the appropriate joint feasible set.

Engineering gap: in a real intermittent network, storage, filling, pressure-dependent consumption, unmeasured boundary flow, phase timing, sensor bias and transient dynamics may invalidate the residual relation or its bounds. Choose a control volume and observation window where these are modeled or bounded. The application must update or invalidate its model after a valve or pressure change rather than reuse a pre-intervention Umax. A detection claim is not a localization or safety guarantee.

Alternative realization: if consumption bounds are weak, construct a more informative independent measurement or restrict the certificate to suitably characterized operating phases; retain an unresolved state rather than treating all positive residuals as leaks. Proposed prototype: a controlled, instrumented volume-balance setup with known draw and leakage conditions, including no-leak draws and timing/phase changes. Check whether the assumed interval covers controlled outcomes and whether threshold classifications are sound within the declared model. No field or prototype execution is claimed.

## 2. Semantic restoration to a verification service

Research mechanism: structural integrity and byte identity are weaker than restoration of application meaning. Suppose a service defines a snapshot using a committed event prefix 1..k with domain invariants and a deterministic projection P. A restored state should equal P(prefix_k) under the specified projection and version, not merely pass storage-format checks.

Useful function: distinguish a restore that meets declared semantic obligations from a syntactically valid but incomplete restore.

Construct a read-only restoration verifier. Inputs: isolated restored database or state, snapshot identity k, application schema and projection version, and an independently justified expected checkpoint or event prefix. Components: restore adapter; version/epoch alignment; deterministic projection or domain-specific reconciliation; invariant comparison; discrepancy report distinguishing confirmed match, contradiction and missing evidence. The verification service must not mutate production state merely to make checks pass.

Illustrative relation: in a simplified append-only ledger with integer balances, opening balances b0 and all committed transfers before k determine expected final balances b_expected = b0 + credits - debits. A restored database containing a valid table and a correct total balance can still assign balances to the wrong accounts. Total conservation is insufficient. Per-account equality to the independently established projection provides a stronger guarantee for the declared balance property. It does not certify all other service semantics, concurrent behavior or future runtime correctness. In a real service, fees, reversals, pending transactions, version changes and the snapshot boundary must be modeled.

Alternative realization: if a complete event prefix cannot be recovered, certify only a stated subset of invariants against an independently authenticated checkpoint; do not call the reduced check full semantic restoration. Data and expected values taken from the same corrupted snapshot are not independent evidence of restoration. Proposed prototype: restore isolated copies with an omitted or misassigned committed operation while structural checks still pass, and compare a version-matched domain projection to the restored state. The proposal is not evidence that any actual product, restore or production system has passed.

## 3. Information sufficiency to an implementable control architecture

Research mechanism: consider x_next=x+u+d, with x in {-2,2}, |u|<=2 and |d|<=1. With only observation |x|=2, every feasible common action has worst-case |x_next|=3+|u|. The best common action u=0 guarantees radius 3, not radius 1. A reliable, timely sign bit enables u=-x and a radius-1 bound under the stated model.

Useful function: construct a controller meeting the specified radius-1 objective without requiring a full continuous-state sensor in this discrete model. Components: sign measurement with correct identification of the declared states; time alignment to the control step; command map +sign -> -2, -sign -> +2; bounded actuator; disturbance and model envelope; fallback status. A sign observation delivered after the decision is unusable for the guarantee. An unreliable sign may produce a larger error. Sensor accuracy, timing, actuator tracking and the plant model must justify the guarantee under actual operation.

If an actuator error eta is bounded by delta, the intended cancellation becomes x_next=d+eta; the corresponding absolute bound becomes 1+delta unless further assumptions are justified. If the target radius 1 cannot be preserved, offer the distinct restricted design with a revised radius or design stronger sensing/actuation. With the original information restriction, u=0 provides the different radius-3 guarantee; it is not an implementation of the radius-1 objective. The value is the minimal-information architecture and explicit performance trade-off, not an assertion that a real plant obeys these equations.

Proposed realization slice: a synthetic discrete controller model or authorized hardware mockup with timing and actuation constraints. Evaluate the intended state-transition property within the model before drawing any physical claim. No actual execution, field deployment or behavioral Skill comparison is represented here.
