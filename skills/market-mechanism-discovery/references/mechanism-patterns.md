# Constructive market-mechanism patterns

Optional technical resource. Use the smallest model that answers the actual functional question. These are standard concepts and design patterns, not an empirical claim of novelty, adoption or superior performance.

## 1. Specify the game or operating rule

Define participants i, admissible private types theta_i, public state s, individual observation/history h_i, permitted messages/actions m_i, allocation x(m,s), transfers t_i(m,s), delivered outcome and settlement rule. A transfer t_i > 0 is a payment *by* i. Specify an outside option U_i^0. Under the explicit quasilinear assumption, U_i = v_i(x,theta_i) - t_i; otherwise use the applicable preferences, liquidity and risk model. Include the organizer's costs, revenues and obligations separately. When allocation is capacity constrained, state the common resource constraints G(x,s)<=0 and the identities of resources across time. Information unavailable to actors at decision time cannot enter their strategies. A central designer can use a variable only if an admissible reporting/measurement/verification mechanism supplies it.

Choose what the mechanism should do: provide a service, coordinate a threshold investment, reveal an operational distinction, allocate scarce slots, pool risk, or remove a bottleneck. State which outcomes count as success. Avoid treating a plausible exchange as proof of buyer demand.

## 2. Check the actual incentive and participation claim

For a direct report mechanism with quasilinear utility and a specified type domain, dominant-strategy incentive compatibility requires for every participant i, true type theta_i, admissible vector r_-i of others' reports (not only truthful reports), and permitted misreport r_i:

    v_i(x(theta_i,r_-i),theta_i)-t_i(theta_i,r_-i)
    >= v_i(x(r_i,r_-i),theta_i)-t_i(r_i,r_-i).

For a sequential mechanism, compare feasible alternative strategies using the actual information and action history, not all actions with hindsight. A Bayesian incentive claim additionally requires justified beliefs/distribution and an equilibrium definition. A condition for unilateral deviations does not rule out collusion, false identities, manipulation of external observables, nonperformance or strategic entry. Consider those only when material.

Distinguish ex post participation at realized states, interim participation given private information and ex ante participation before types are known. Verify the relevant outside option and timing. Payment feasibility and utility feasibility differ; an actor may value a contract but be unable to finance it. For an organizer with realized cost C and external funding F, no-deficit at that state requires sum_i t_i + F >= C, counting only realized available resources. Exact balance requires equality; conservation requires complete transfers including residuals. A payment promised at t+1 cannot fund an obligation at t without a feasible financing bridge. Do not label an equilibrium guaranteed, unique or stable without the respective argument.

## 3. Construct alternatives by changing the scarce coordination primitive

| Friction | Possible operation | Crucial limitation |
|---|---|---|
| High fixed cost, fragmented demand | Threshold contingent commitments; opt-out if the threshold is not reached | Free riding, correlated cancellations and enforcement |
| Private value/cost | Posted terms, menu, auction or verified service tiers | Incentive properties depend on type and utility domain; do not assume types are measurable |
| Matching or scheduling | Pool requests, use explicit compatibility, capacity and reservation intervals | Individual matches can exceed shared capacity; verify joint allocation |
| Uncertain quality | Acceptance criteria, staged settlement, verification or escrow | Verifier trust, cost, dispute resolution, legal and privacy scope |
| Temporal mismatch | Pre-commit scarce slots, stagger fulfillment, condition settlement | Deadlines, liquidity and irreversibility; contracts cannot create capacity |
| Exposure to shared risk | Separate liability and funding, conditional transfer or reserve | Common shocks, adverse selection, moral hazard and tail dependence |
| Underused complementary resources | Bundle or reciprocal exchange; a clearing coordinator | Joint feasibility, outside options, nontransferable obligations |
| Repeated interactions | Reputation or history-conditioned rules, repairable commitments | Identity, observation error, entry effects, retaliation and privacy |

Do not force a more elaborate institution when a simple price or direct contract solves the problem. Where useful, compare changing information, allocation, payment, timing, participant eligibility or the objective. Use a real constraint or counterexample to explain why a particular change matters.

## 4. Preserve joint worlds and dynamic consequences

Model the same background conditions when comparing two mechanisms, and generate each mechanism's own endogenous participation, reports and outcomes. A market's participants and feasible set can change because of the new arrangement. State how selection, strategic response, feedback, financing, availability and future capacity are represented. Do not remove an unfavorable participant/world because it would not select the proposed mechanism unless the selection rule is part of the model.

An outer family can support a universal guarantee when proved across the entire outer set; a single admissible trajectory can establish possibility or refute a universal claim. Samples and marginals are not exhaustive joint worlds. For a mechanism class P with a common objective and appropriate uncertainty, use a justified robust bound or paired comparisons; see the shared semantic reference only if needed. Do not attach probabilities to scenarios without an appropriate model. Design a feasible fallback for failure or indeterminacy. A different design can trade efficiency for feasibility, budget balance or privacy; state the trade-off rather than claiming all properties simultaneously.

## 5. From mechanism to useful next investigation

Report enough of a transaction trace to make the rules operationally inspectable. Identify which assumptions are already evidenced and which are not. Consider what would distinguish demand friction from lack of underlying demand, unavailable capacity from bad matching, and genuine risk sharing from risk relocation. Propose informative measurement, conceptual prototype or consent-based participant research if the task calls for it. Field validation and business assessment are separate capabilities, not necessary gates for a sound conditional design. Apply local legal, consumer, data, fairness and financial obligations based on current authoritative information before any real deployment. Avoid unsupported claims that a contractual or financial structure is permitted.
