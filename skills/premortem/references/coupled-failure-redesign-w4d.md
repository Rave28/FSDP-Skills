# Coupled failure and constructive redesign

## Build a causal scenario, not an imagined fact

For a specified failure target, use one consistent scenario with precursor, transition, shared quantities, response, observed indicator, feasible action and resulting effect. A claim of possibility needs an admissible scenario; a ranking of probabilities requires a model or evidence for the relative likelihood. A high-consequence possibility can justify a conditional recommendation even without a probability. Do not invent odds from the premise that the plan failed.

A compact representation is x_(t+1)=F_t(x_t,a_t,w_t), where states include relevant capacity and pending commitments, w denotes disturbances and a denotes decisions using information available at the decision time. This is a modeling aid, not a required formalism. Make common causes and feedback explicit. Use the same shared disturbance across counterfactual policy comparisons when justified; a changed policy may induce different later histories and behavior. Do not use retrospective knowledge to choose an action at an earlier time.

## Look for interactions that individual risk cards miss

- **Common cause:** nominally distinct safeguards share one dependency. A correlated loss of service is not two independent failures.
- **Capacity coupling:** emergency actions each fit in isolation but compete for the same staff, liquidity, physical resource or deadline.
- **Timing coupling:** verification or escalation consumes the window needed for the intervention.
- **Feedback:** the preventive action changes demand, participant incentives, available information or later load.
- **Risk transfer:** the metric improves for one actor while a required system or other actor fails.

Construct a joint witness where the issue is consequential, or label it as an unresolved plausible mechanism. Do not infer joint feasibility merely from pairwise feasibility.

## Worked example: retry controls share one capacity budget

A service must complete 8 ordinary work units before a deadline. It has 10 processing units available during that window, no additional workers, and each retry consumes one unit. Under a declared disturbance, four completed attempts fail validation and require one additional attempt each. No tasks may be dropped or delayed. The load becomes 8+4=12. Independent tests of the ordinary batch (8 <= 10) and the retry batch (4 <= 10) both pass, but their combined demand cannot fit. The failure requires no speculative independent probability.

One alternative is a validated preprocessing mechanism that eliminates at least two of the four additional attempts after accounting for its own overhead (net saving of at least two units). This is a conditional design requirement, not an established implementation. Another is a genuinely available reserve of at least two units by the deadline, with compatible job eligibility and dependencies. A third changes the service commitment to allow selected deferred tasks, explicitly changing the deadline objective. Prioritizing retries alone cannot guarantee all 12 units complete in 10 slots. A control that drops two tasks silently satisfies a throughput proxy, not the original service obligation.

An early indicator can be the cumulative required-work lower bound relative to remaining capacity. If the indicator becomes usable only after the reserve activation cutoff, it does not establish preventability. If reserves share the same failed resource, they do not restore the claimed guarantee. Verify the actual scheduling conditions before asserting sufficiency; aggregate units alone need not imply a feasible schedule.

## Select prevention, not merely plausible advice

For each proposed revision, identify which link it blocks, the new operating assumptions, joint resource requirements, action deadline, remaining failure modes and what success would look like. Test the revised model forward, conceptually or with an authorized concrete check. Preserve alternatives that protect different outcomes, and avoid demanding a redesign when the original plan can be adequately repaired. No need for a formal reverse-reachability or minimax synthesis unless that is the actual unresolved question.
