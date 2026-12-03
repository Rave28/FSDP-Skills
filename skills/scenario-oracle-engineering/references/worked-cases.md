# Worked cases and interfaces

These are public design examples, not hidden benchmark cases, actual application traces or model evaluation results. Use them to learn a transformation; invent fresh lawful cases for the user's task.

## A. Scientific law and calibration: a partial oracle needs an anchor

At four allowed integer input settings (-1,0,1,2), response outputs are integers in [-4,4]. Require zero origin, oddness and doubling at the admitted settings. These relational checks allow five joint vectors, including the incorrect zero vector if the intended unit-gain response is f(x)=x. Add the independently established unit anchor f(1)=1. Now the only admitted vector is (-1,0,1,2). The target f(2)=2 needs just the doubling relation and anchor; the complete four-output relation requires four checks. `examples/response-unanchored.json` and `examples/response-anchor.json` encode the case. This is an exact relation closure over the declared finite domain; it cannot certify response at x=3 or a real instrument's scale. If a measured anchor has uncertainty, encode the resulting allowed relation or use a continuous bound. With several calibration gains/drifts, check all nuisance directions.

## B. Computational mechanism: detecting is not diagnosing

Let intended f(a,b)=a+b, and five toy rival implementations ignore a, ignore b, add an offset of one, add ab, or add 2ab. On the axes the last two agree with the intended law. The test f(1,1)=2 fails on all five, so one offered check detects every listed fault. It cannot tell them apart. Axis checks plus a residual-bound check |f(1,1)-f(1,0)-f(0,1)+f(0,0)|<=1 separate the interaction strengths, while the exact mixed case ensures detection. This weaker check is valid for the true law and is useful for diagnosing the two faults; it does not excuse a nonzero residual. `examples/fault-diagnosis.json` contains predicted exact verdicts; the helper finds one detection check and a four-check minimum for detection plus distinct fault class discrimination. One offered false oracle rejects the true law and is excluded. Adding new fault families may require new tests. A failure signature narrows the declared classes, not the actual unique root cause of an arbitrary unknown system.

## C. Coupled construction: coverage without invalid cases

`examples/constrained-interactions.json` implements the binary a,b,c example with a+b<=1. Six scenarios are feasible; all eleven feasible pair interactions require at least five scenarios. The simple lower bound is four, and the exact helper finds five. Pairwise coverage alone says nothing about all possible triple interaction failures. Preserve constraint feasibility and the intended observation at each case.

## D. Mathematics and optimization: unknown optimal value

A user asks for a solution to a constrained assignment problem where the optimum is unknown. Construct independently checkable feasibility predicates (one assignment per object, each resource capacity, conflict graph) and a sound lower bound from a relaxation. A proposed solution of objective U and a lower bound L establish L<=optimum<=U if both are valid. If L=U, they form a complete optimality certificate. Without that equality or another proof, label feasible, not optimal. Metamorphic relabeling of interchangeable resources preserves feasibility and objective only if their capacities/constraints genuinely match; a permutation changing eligibility is outside the relation. Test a feasible but nonoptimal solution to ensure the checker does not falsely claim optimality. Do not conflate theorem proving, search failure and a certificate parser error.

## E. Physical sensing: design a useful partial oracle

Two synchronized measurements of a conserved mass system can establish an interval of possible loss with errors, but conservation alone cannot identify whether an unobserved withdrawal or a leak generated the loss. Construct a lawful pair changing the mechanism while preserving the measured total and all shared boundary conditions. Propose an independent withdrawal reference or selective measurement if available. Use the actual hydraulic law and measurement timing, not synthetic labels as field truth. Scenario/Oracle Engineering supplies the contrast and conservation check; Dataset Engineering owns record collection and reference labels; Experiment Architect owns safe preparation and acquisition design; field admission owns the evidence level. Do not run a physical intervention without appropriate authorization and safety constraints.

## F. Agent traces: check actual observables and allow unknown

A trace can contain a predicted phrase yet omit a required action, or contain an action label without durable effect. Construct positive, negative and missing-observation scenarios, and bind the oracle to the actual outcome/transition with the needed identity and evidence. A mock run exercises the mock path, a recorded trace exercises replay checks, a live run is separate. Never credit a missing fixture or skipped test as a successful live check. Maintain accepted controls and independent references. No authorization is inferred from a scenario description.
