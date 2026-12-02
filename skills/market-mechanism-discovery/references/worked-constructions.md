# Worked mechanism constructions

All numerical values below are invented teaching examples in fictitious units. The constructions demonstrate the intended distinctions; they are not empirical results, customer validation, novelty claims or tested deployments. No external participant data are required.

## A. Shared service: efficient allocation is not budget balance

Input: Two participants may use a nonrival shared service costing 8. Their realized quasilinear values for provision are (7,2), with zero outside utility. Consider the mechanism over nonnegative types, with provision if reported total value is at least 8 (fixed tie convention). Transfers are payments by users.

Incumbent equal-share contract: provision requires both to accept a payment of 4. At (7,2) the second user refuses, despite total value 9 exceeding cost 8. The shared service is socially efficient under the assumed preferences but that arrangement fails to coordinate it.

Candidate 1: if participant roles and a fixed tariff assignment are publicly identifiable, a contingent take-it-or-leave-it contribution of 6 from the first role and 2 from the second funds provision exactly when both accept and funds are actually available. At this profile utilities are 1 and 0; provision is feasible and both are weakly willing. Assume indifferent participants accept or state that tie uncertainty explicitly. It does not establish efficiency over all profiles, hidden-role eligibility, strategic robustness to repeated bargaining or actual demand. Reversal of values can defeat a fixed asymmetric tariff.

Candidate 2: in the static direct-report model, the efficient pivotal-payment mechanism (cost included in the social choice objective) charges max(0,8-v_other) for each user when service is provided, and zero otherwise. At (7,2), payments are 6 and 1, so total receipts are 7 and the organizer has a deficit of 1. Utilities are each 1. The dominant-strategy property is the usual VCG property under the stated quasilinear model and report domain; the calculated deficit at this profile alone does not prove a general impossibility theorem. It demonstrates why a truthful efficient allocation rule cannot simply be declared self-funding. No available subsidy is assumed.

Useful result: the bottleneck is not service technology but the coordination/payment rule. A fixed contingent tariff can solve a restricted known-role instance while a broader efficient reporting mechanism needs a financing solution or property trade-off. Compare actual roles, tariff acceptability, type uncertainty, compliance and cost before claiming a viable market.

## B. Pool delivery slots without inventing supply

Input: A provider has one delivery resource usable in each of two distinct periods. Two requests, A and B, both need one slot, A must be fulfilled in period 1, B can be fulfilled in period 1 or 2. Each values timely completion at 5; each completed service consumes one real slot and costs 2. All numbers, deadlines and capacity are known in this illustrative model.

Incumbent: local request handling promises both period-1 service. Each promise is individually feasible; together they consume two period-1 slots when only one exists. Revenue promises do not fix this contradiction.

Construct a reservation mechanism: publish the two slots, take contingent requests with acceptable windows, assign scarce slots to narrower windows first in this particular instance, issue binding nonduplicated reservations (A,1),(B,2), and collect a posted payment of 3 from each upon verified fulfillment, assuming the provider can finance the service before collection. Release any cancelled reservation only once. Both have surplus 2, the provider receives 6 against costs 4, and capacity is satisfied. This establishes a feasible transaction witness, not optimality or incentive compatibility of a general earliest-deadline allocator. If customers can misreport deadlines or cancellation releases are delayed, different mechanisms may be required. If the provider lacks working capital, add a lawful funding/escrow option or restrict the claim.

Useful result: coordination converts feasible aggregate capacity into realized joint feasibility. Investigate actual request flexibility, cancellation times, binding slot ownership and funding constraints; do not assume this establishes demand, profit or adoption.

## C. Verifiable milestones versus opaque quality

Input: A supplier can deliver a contract with verifiable intermediate output and final output; the buyer values a completed job, but cannot observe effort or private supplier cost. In the stylized instance the supplier needs 4 units to fund stage 1 and 3 more to fund stage 2, has no spare cash, and the buyer's maximum authorized total payment is 10. A final-only payment of 10 cannot finance stage 1 by itself.

Construct a transparent staged mechanism: make 4 units available before stage 1 through an agreed and lawful advance or financing channel; upon verified stage-1 output release 3 more before stage 2; release the final 3 upon verified completion. Separate escrow balances, transfers and the party bearing any unrecouped advance. The buyer's budget is respected on the successful path, and the supplier has funds at the required times if the channels are available and settlement is timely. But the initial advance exposes the buyer or financier to nonperformance; a milestone verifier, defined acceptance criteria, cancellation and dispute handling are necessary for a broader guarantee. A final-only contract might be preferable if alternative credit exists. The staged design does not establish optimal contracts, truthful effort, a credit-worthy borrower or legal enforceability.

Useful result: payment time and usable funds can be a more consequential design variable than total price. Preserve this distinction when comparing guarantees, financing arrangements and operational risk. Obtain actual participant terms and lawfully available information before proposing implementation.
