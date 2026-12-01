# Consequential doubt and constructive repair

## Locate the weakest necessary premise

Work from the intended property to the actual code or mechanism. Ask what must be true for the implication, which evidence establishes it, and whether another observation could falsify it. For a proof under premises A, do not assume A from a passing test of its consequence. A counterexample must satisfy the governing constraints; a hostile case outside the contract is a boundary question, not a refutation.

Use a concrete witness or check where possible: a conflicting interleaving, a valid input at a boundary, an API version mismatch, a shared capacity obstruction, a failure of a proof obligation, or a discrepancy between measured and intended outcomes. If one counterexample defeats the broad claim, recover any narrower guarantees and retain the case for regression when appropriate.

## Example: a local deduplication table does not certify external exactly-once effects

Claim: a worker invokes a remote action exactly once because it checks a local processed-ID table and writes the ID after the remote call. Assume the remote action is non-idempotent, a response may be lost, the worker can crash, and the receiver does not share the local transaction.

Admissible interleaving: the receiver applies the action, the worker crashes before its local ID write, and the same request is replayed. The local table has no record, so the remote effect may repeat. A local unit test in which the remote call and database write always return successfully cannot distinguish this case. A second reviewer using the same assumption about successful acknowledgements cannot establish the missing guarantee.

A candidate repair is a receiver that atomically deduplicates the same persistent operation identity with the external effect, in the relevant durable state, and retains deduplication evidence over the retry window. Under that explicit contract, repeated delivery of the same ID can support at-most-once effect; at-least-once completion additionally needs a progress/delivery assumption. Another alternative makes the downstream action intrinsically idempotent if its semantics permit. If neither contract is available, represent an uncertain outcome and reconcile before any replay; do not claim exactly-once. A transactional outbox alone does not prove remote deduplication. These are conditional design conclusions, not claims about a particular deployed API or proof of a current repository defect.

## Separate evidence modes

| Mode | What it can establish | Important limitation |
| --- | --- | --- |
| Same-session critique | A reasoning gap, valid local derivation or counterexample | Shares context and model; not an independent reviewer run. |
| Separate derivation/checker | Some independent implementation logic | May share specification, data and mathematical premise. |
| Real fresh-context reviewer | A distinct actually observed review result | May share model family, inputs or hidden assumptions. |
| Authorized cross-model reviewer | A distinct observed model response | Does not imply independent observations or truth. |
| Independent measurement or valid proof | Evidence for the specific empirical or formal claim | Requires the relevant design, assumptions and scope; neither is universal validation. |

## Shared oracle example

Two implementations accept a record when a reference label is true. Both agree with all reference labels. If those labels omit a necessary condition of the intended contract, both can pass while both violate that contract. Construct an input satisfying the reference predicate but not the intended condition, if one exists, and compare against the correctly stated requirement. A third implementation with the same oracle is not a new source of truth. If no admissible separating case can be found, do not claim the alleged mismatch is proved; state the unresolved relationship.

## Repair without redundant review

Match the next operation to the unclosed obligation. If a source check establishes the API contract but the code may violate it, inspect the actual mapping or test the relevant execution path. If a valid counterexample already establishes failure, repair or narrow the claim rather than collecting votes. If a current regression suite already checks the decisive requirement under matching assumptions, reuse its actual result. If a proof relies on a missing implementation invariant, a new reviewer cannot supply it by agreement alone. In consequential cases preserve the necessary premise, exact changed behavior, failure witness, proposed repair and verification boundary. Stop unproductive referrals and distinguish an unresolved defect from a recommendation about it.
