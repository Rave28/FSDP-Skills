# Scientific demonstrations and practical use cases

FSDP Skills are meant to change what an agent can investigate or construct—not simply add a longer prompt. These small examples expose the mathematical structure, a checkable result and the limits of each method.

Five demonstrations below use existing repository fixtures, replayed with Python 3.12 and SymPy 1.14. The sixth is a separate analytical illustration. They establish the stated results for their inputs, not comparative model gains, scientific novelty or field performance.

Run commands from the repository root. See [installation and dependencies](INSTALL.md) for host setup. The allocation example requires SymPy (`python -m pip install sympy==1.14.0`).

| Demonstration | Distinctive operation | Result |
| --- | --- | --- |
| [Decision under partial observation](#1-decision-under-partial-observation) | Infer the target directly, not the entire hidden state | Strictly positive contrast; sharp interval [0.3, 1.5] |
| [Exact polynomial proof](#2-exact-polynomial-proof) | Construct and verify a nonnegativity certificate | Two squares; exact minimum zero |
| [Uncertain population transitions](#3-uncertain-population-transitions) | Bound outcomes over all compatible couplings | Between 20% and 100% move |
| [Certified resource allocation](#4-certified-resource-allocation) | Pair feasible construction with a dual upper bound | Exact optimum 10 at (2, 2) |
| [Heat recovery limit](#5-heat-recovery-limit) | Combine a feasible transfer plan with a temperature cut | Maximum recovery 70 of 100 |
| [Design a better measurement](#6-design-a-better-measurement) | Change the observation to cancel a nuisance | Sharp worst-case estimation error ε |

## 1. Decision under partial observation

**Problem.** Let x₁ and x₂ be in [0,4], and an unknown nuisance z in [0,1]. The measured sum x₁+x₂+z lies in [7.8,8.2]. Can an action contrast x₁+x₂−6.5 be certified positive without identifying any individual component?

**Result.** `TARGET_BOUNDED`, `POSITIVE`, sharp interval [3/10, 3/2]. The lower bound follows from x₁+x₂ ≥ 7.8−1; the upper bound follows from x₁+x₂ ≤ 8. Compatible endpoint states (x₁,x₂,z) are (4,2.8,1) and (4,4,0). Both attain the respective bound.

The same reasoning also gives a measurement design threshold: if the band is centered at 8 with hard error radius e ≥ 0, strict positivity is guaranteed exactly when e < 0.5. At e = 0.5, (4,2.5,1) is a compatible zero-contrast witness; the guarantee fails.

```sh
python -B skills/target-first-inference/scripts/aggregate_target.py --input skills/target-first-inference/examples/aggregate-target.json
```

**Practical application:** choose between process settings or interventions when only an aggregate observation is available. Ask: “Bound the action contrast over all compatible states. Give endpoint witnesses and the measurement accuracy needed to settle the decision.”

**Limit:** continuous box, one shared aggregate band, exact coefficients and a hard error bound. No asserted calibration, probability or physical deployment.

[Skill](../skills/target-first-inference/SKILL.md) · [Fixture](../skills/target-first-inference/examples/aggregate-target.json) · [Method](../skills/target-first-inference/references/aggregate-target-certificates.md)

## 2. Exact polynomial proof

**Problem.** Prove that p(x,y) = 2x²−2xy+y²−2x+1 is nonnegative for every real x,y, without relying on numerical sampling.

**Result.** `EXACT_QUADRATIC_SOS_CONSTRUCTED`, `CERTIFICATE_VALID`, empty identity residual. The certificate is

p(x,y) = (1−x)² + (x−y)² ≥ 0.

Both squares vanish at (1,1), proving the exact minimum is zero. The identity can be checked by expansion.

```sh
python -B skills/algebraic-proof-certificates/scripts/polynomial_certificate.py skills/algebraic-proof-certificates/examples/quadratic.json
```

**Practical application:** verify nonnegative energy functions, loss expressions or algebraic design inequalities. Ask: “Find a certificate for this lower bound and verify the exact identity; report failure rather than claim a proof if no supported certificate is found.”

**Limit:** supports declared algebraic premises and certificate forms; it is not a general proof assistant and does not establish that a physical model is correct.

[Skill](../skills/algebraic-proof-certificates/SKILL.md) · [Fixture](../skills/algebraic-proof-certificates/examples/quadratic.json) · [Method](../skills/algebraic-proof-certificates/references/certificate-contract.md)

## 3. Uncertain population transitions

**Problem.** Two snapshots give category proportions (60%,40%) and (40%,60%), with no record-level linking. What fraction of a closed population changed category?

**Result.** `SHARP_RANGE`, [1/5,1]. If a is the fraction remaining in the first category, feasible couplings have 0 ≤ a ≤ 2/5 and total moved fraction 1−2a. Two extremal compatible transition tables are:

| Coupling | First → first | First → second | Second → first | Second → second |
| --- | ---: | ---: | ---: | ---: |
| Minimum movement | 2/5 | 1/5 | 0 | 2/5 |
| Maximum movement | 0 | 3/5 | 2/5 | 0 |

```sh
python -B skills/optimal-transport-and-matching/scripts/transport.py skills/optimal-transport-and-matching/examples/coupling-range.json
```

**Practical application:** assess workforce transitions, inventory movements or scientific cohorts when marginal counts are known but individual trajectories are not. Ask: “Give the sharp range, two compatible couplings attaining the endpoints and the additional information needed to narrow it.”

**Limit:** assumes a fixed population, declared marginals and allowed couplings; it does not recover actual individual trajectories.

[Skill](../skills/optimal-transport-and-matching/SKILL.md) · [Fixture](../skills/optimal-transport-and-matching/examples/coupling-range.json) · [Method](../skills/optimal-transport-and-matching/references/contract.md)

## 4. Certified resource allocation

**Problem.** Maximize 3x+2y subject to 0 ≤ x,y ≤ 10, x+y ≤ 4 and 2x+y ≤ 6.

**Result.** `OPTIMAL_CERTIFIED`, maximum 10 at x=y=2. Adding the two resource inequalities gives 3x+2y ≤ 10. The feasible point attains that upper bound, so neither a better unexplored point nor a numerical approximation is required for this proof.

```sh
python -B skills/optimization-duality-certificates/scripts/exact_lp.py skills/optimization-duality-certificates/examples/allocation.json
```

**Practical application:** allocate materials, capacity or time in a continuous planning model. Ask: “Produce a feasible allocation and an exact upper bound in the original constraints; explain which constraints certify optimality.”

**Limit:** bounded continuous rational linear programming. Integer choices, uncertain resources and nonlinear constraints require different treatment.

[Skill](../skills/optimization-duality-certificates/SKILL.md) · [Fixture](../skills/optimization-duality-certificates/examples/allocation.json)

## 5. Heat recovery limit

**Problem.** Two isothermal hot streams supply 40 energy units at 500 K and 60 at 350 K. Two cold duties require 70 at 400 K and 30 at 300 K. Direct transfer requires a minimum temperature difference of 20 K.

**Result.** `MAX_DIRECT_RECOVERY`, recovered heat 70; external heating and cooling each 30. Transfer 40 from 500 K to 400 K and 30 from 350 K to 300 K. The 400 K demand of 70 can draw only from 40 eligible hot units, leaving at least 30 unmet; no direct plan can recover more than 70.

```sh
python -B skills/energy-and-exergy-system-design/scripts/energy.py skills/energy-and-exergy-system-design/examples/recovery.json
```

**Practical application:** screen industrial heat-integration opportunities before equipment selection. Ask: “Give a feasible heat transfer plan and a temperature-cut certificate; distinguish the theoretical direct-transfer limit from equipment feasibility.”

**Limit:** ideal isothermal duties and a specified minimum approach; no exchanger sizing, heat pump, operating cost or site-specific validation.

[Skill](../skills/energy-and-exergy-system-design/SKILL.md) · [Fixture](../skills/energy-and-exergy-system-design/examples/recovery.json) · [Method](../skills/energy-and-exergy-system-design/references/contract.md)

## 6. Design a better measurement

**Analytical illustration (not a CLI fixture).** Suppose a desired signal θ is measured with unknown additive bias b, but an intervention can reverse the signal without reversing the bias:

- y₁ = θ + b + e₁
- y₂ = −θ + b + e₂
- |e₁|, |e₂| ≤ ε

A single reading cannot separate θ and b without further restrictions. The two readings yield θ̂ = (y₁−y₂)/2 and |θ̂−θ| ≤ ε. This is a sharp worst-case guarantee: θ=ε and θ=−ε can both produce y₁=y₂=0 with b=0 and admissible errors. No estimator of those readings alone can guarantee error below ε.

**Practical application:** design a reversal experiment for a sensor or instrument whose offset is unknown. Ask: “Can I transform the experiment so the target reverses while the nuisance remains invariant? Derive the error bound and identify the assumptions that would break it.”

If the offsets differ between readings, the estimate also carries half their difference. The reversal must be physically feasible and offset stability must be tested. This is an illustrative mathematical construction inspired by the documented method, not evidence that a particular AI host independently discovered it.

[Creativity First](../skills/fsdp-creativity-first/SKILL.md) · [Construction patterns](../skills/fsdp-creativity-first/references/construction-patterns.md) · [Observability Design](../skills/fsdp-observability-design/SKILL.md)

## Combine methods for a real investigation

| Goal | Suggested sequence | Evidence to retain |
| --- | --- | --- |
| Decide with incomplete measurements | [Target-First Inference](../skills/target-first-inference/SKILL.md) → [Observability Design](../skills/fsdp-observability-design/SKILL.md) | Joint constraints, target range, decision-breaking witness, feasible measurement plan |
| Develop a new scientific construction | [Creativity First](../skills/fsdp-creativity-first/SKILL.md) → [Algebraic Proof Certificates](../skills/algebraic-proof-certificates/SKILL.md) when applicable | Candidate mechanism, assumptions, exact identity or counterexample |
| Evaluate a feasible engineering intervention | [Energy and Exergy System Design](../skills/energy-and-exergy-system-design/SKILL.md) → [Optimization Duality Certificates](../skills/optimization-duality-certificates/SKILL.md) when a rational LP fits | Physical premises, feasible plan, certified bound, unresolved field constraints |

These combinations are proposed workflows, not executed comparative experiments. Select only the Skills relevant to the actual question, and carry forward the assumptions and evidence rather than just the conclusion.

[Browse all Skills](../README.md#all-skills) · [Open the local Explorer](INSTALL.md#skill-explorer)
