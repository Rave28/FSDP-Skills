# Application construction: scoped illustrative cases

Recovered from the reader-exposed reference of the same name during Wave 018. These are derived toy designs, not observations of product performance, model behavior, scientific priority or field safety. Use their reasoning moves, not their parameters, in a real design.

## Case 1 - From a regularity bound to an interval monitor

**Source proposition.** Let a scalar signal `f` be L-Lipschitz in time on an interval covered by samples at `t_i`, with maximum adjacent spacing h and both interval endpoints sampled. If `y_i = f(t_i)+e_i`, `|e_i| <= eps`, then for any time `t` there is a sample no farther than h/2, so

`f(t) <= max_i y_i + eps + L*h/2`.

Likewise `f(t) >= min_i y_i - eps - L*h/2`. These bounds apply only to the declared covered interval, not a future interval or a gap with no sample on either side.

**Operational target.** Determine whether a recorded interval was entirely below a specified upper threshold H without observing every instant. This is a conditional interval certificate, not a general predictor or real-time safety guarantee.

**Constructed architecture.** A sensor produces `(measurement, acquisition_time, calibration_version, quality)`; the acquisition layer detects missing samples and time-order errors; the bound engine uses a justified regularity bound L and error envelope eps for the current operating regime; the interval classifier returns:

- `BELOW_BOUND` if the upper bound is strictly below H;
- `EXCEEDANCE_WITNESS` if a valid sample satisfies `y_i-eps >= H` (the sample itself witnesses a threshold-reaching value);
- `UNRESOLVED` otherwise, including missing or unjustified L/eps.

Store interval endpoints, actual maximum gap, error/regularity provenance and coverage. Distinguish closed historical windows from live intervals: for a causal live certificate after the last sample, the bound uses elapsed time since the last available sample, not h/2 from a future sample. Account for sensor/transport/processing latency. A deployment that triggers control changes may invalidate the old regularity bound; supply a justified piecewise regime bound or abstain during transitions. No implied safety-certified actuation.

**Design witness.** Conditional on L=2 units/s, h=1 s, eps=0.1 units and max observed value 6 units on a covered interval, the upper bound is 7.1 units. With H=8 units this certifies the *recorded interval* under the stated assumptions. It says nothing about an unsampled future interval, physical availability of L, calibration validity, or system safety.

**Strong conventional alternative.** A simple sampled threshold alarm can witness an observed exceedance but cannot by itself exclude a hidden peak between samples. If hidden peaks are immaterial, use the simpler alarm.

**Prototype proposal.** Implement a bounded interval-classifier adapter with synthetic Lipschitz signals, timestamps, measurement errors and missing-sample cases. Separately recover defensible field regularity and calibration evidence for any real use. The proposed synthetic check could assess the implementation of the conditional bound; it cannot establish the real regularity or safety claim. No experiment was run in authoring this reference.

## Case 2 - From setup-cost amortization to a latency-aware batching service

**Source proposition.** In a simplified sequential service model, one batch of m items incurs fixed setup time s and per-item processing time p. Its service time is `s+m*p`; a full-batch throughput bound is `m/(s+m*p)` for positive s,p. This improves with batch size and approaches `1/p`, but says nothing about queueing or end-to-end latency.

**Constructed application.** Design a request service that uses a bounded collection queue, batch-size/deadline scheduler, processing adapter, request-identity deduplication, completion acknowledgement and backpressure. The scheduler chooses a batch size and closes a partially filled batch when a deadline requires it. Specify input arrival clocks, queue capacity, service time distribution, completion semantics and admission policy. If a result can only be used before an action deadline, distinguish processing completion from usable delivery.

**Feedback trap.** Batching may delay acknowledgements, prompting callers to retry. Then deployment changes effective traffic. With external rate `lambda_ext`, the additional retry traffic `lambda_retry(policy,history)` depends on latency and retry policy. A necessary load/capacity comparison must use the traffic actually reaching the corresponding queue and the actual service regime; a deduplication layer may reduce processing work without reducing ingress load. Do not use the full-batch capacity as a sufficient guarantee of stability or deadlines. Partial batches, stochastic arrivals, retries and service tails need their own model. A coupled policy comparison should preserve justified shared external arrivals/disturbances, not force identical endogenous retry histories.

**Mechanism-preserving redesign.** Use a stable request identity, bounded retry/acknowledgement contract, partial-batch timeout, admission limits and a direct path for urgency where admissible. These are design components, not claims of optimality. With tight deadlines or low demand, unbatched processing may be the strongest design. For a full throughput or latency guarantee, derive the closed-loop regime or bound it under a declared policy and arrival model. Retain setup amortization as a useful component even when the original full-batch policy is rejected.

**Prototype proposal.** Create a single service adapter that accepts a bounded supplied arrival trace and exposes batch formation, service starts/ends, acknowledgements, deduplication, deadline misses and queue occupancy. A later authorized experiment could compare equivalent workloads under the same external arrival model while permitting each policy's induced retries. The primary open design question is whether overhead reduction survives the deadline and feedback constraints; no performance claim follows from the toy capacity expression alone.

## Interface question

When a consumer asks for a guarantee, carry the mechanism's actual assumptions, evidence level, regime, joint uncertainty, feasibility and timing rather than sending only a headline result. A valid mapping from a mathematical object to a software variable or physical component does not establish that the required observation, control or field measurement is available. Preserve meaningful losses of information and limits. Construct the best supported function without requiring the whole original scientific model to be identifiable.
