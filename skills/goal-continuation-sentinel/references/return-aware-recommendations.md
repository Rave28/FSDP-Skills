# Goal-Anchored Continuation and Return Protocol (GACR), v1.2

## Purpose and trigger

Improve the accuracy of the assistant's own consequential recommendations, especially when a user commonly accepts the proposed next step. Treat a proposal as an action candidate, not a new project goal. Run this operation at meaningful direction decisions: entering or exiting a detour, changing the current goal or roadmap, reaching a milestone, resuming after interruption, a repeated deferral, or conflicting next-step choices. Do not require a Sentinel card at every response or interrupt clear authorized direct work. This is an advisory protocol, not an autonomous scheduler or authority grant.

## 1. Recover the governing structure

Recover the smallest current source-grounded view that can distinguish the candidate actions. Keep these roles separate:

| Role | Meaning |
| --- | --- |
| Governing objective | The owner's intended outcome, possibly a set of distinct objectives, with its applicable revision and scope. |
| Roadmap | Current milestones, dependencies, priorities and permitted alternatives serving that objective. It is adaptable, not a fixed universal schedule. |
| Principal mission | Work currently selected to advance a governing objective; a project may have more than one active principal mission. |
| Actual active mission | What is being worked on now, which may be a temporary detour or an independently authorized branch. |
| Next operation | A concrete action and the expected property, knowledge or deliverable it would add. |

Bind source project and destination project separately when work transfers between them. Establish source/revision, evidence status, permission, and applicable owner decision where they change the choice. A historical plan is not automatically current. A broad delegation can authorize selecting operations and changing an implementation plan without repeated approval; it does not justify ignoring explicit goals, protected work or project gates. If the governing objective cannot be recovered, label that uncertainty. Continue a useful common action if it does not depend on the disputed direction; ask only when the ambiguity materially affects the result.

Classify the candidate operation as MAIN (direct advancement), ENABLING (a required property or dependency), EXPLORATORY (a potentially useful new question), SIDE (a distinct complementary objective), REPAIR (correction of an affected result), REFINEMENT (method/infrastructure improvement), RETURN (resume a parent obligation), or REPLAN (revise the live plan). Labels describe the actual function, not merit. Multiple relations are possible; name the operative one. In a method-development project, a Skill revision may be MAIN, not REFINEMENT. In open science, exploration may be the governing objective itself. Do not classify from the topic alone.

## 2. Capture a return contract at a material detour

A temporary mission is a scoped interruption, not every nested task. Preserve its return information in the existing roadmap, context anchor, or response checkpoint. A durable frame may use:

```
mission_id; goal_id/revision; project and roadmap revision
parent_mission; reason for detour; scope and actual authority
expected contribution or exploratory question
exit condition / reconsideration event (distinct from acceptance)
return obligation ID; entry revision and source locator
unfinished parent dependencies; negative results; protected exclusions
```

For a brief detour, a single sentence may suffice: "After the source check resolves P (or identifies why it cannot), re-evaluate the pending proof obligation O under the current assumptions." Use stable obligation identities if available. The return target is a required property, decision or question, not only the last suggested command. A return obligation can be conditional on a capability or a result; do not declare it ready from its recorded existence.

Capture nested parent relationships: A -> temporary B -> temporary C returns through the relevant B obligation, then re-evaluates A. Do not discard B's unresolved work by jumping directly to A. A return may bypass a former parent only after a source-grounded reconciliation explicitly settles, transfers, parks or supersedes its obligations within scope. Parallel persistent branches form a frontier, not a LIFO stack. Distinguish "deferred with a re-entry condition" from "completed" and "cancelled".

An open-ended research detour need not have a fixed number of iterations or a predetermined answer. Choose a meaningful review event, such as settling the critical ambiguity, establishing a new invariant, exposing an obstruction, reaching a substantive milestone or materially changing the feasible set. A reached boundary calls for re-evaluation, not automatic closure. Retain any valuable discoveries and unsolved obligations.

## 3. Resolve the live return target

At exit or a material change, inspect what was actually achieved and its evidence level. Update only affected dependencies; do not credit a provisional output against an unmet stronger requirement. Resolve the parent obligation against the current roadmap and current authority. Cases:

- Still applicable and ready: compare resuming it against further detour work.
- Revised or superseded: recover the current definition/replacement and check that it still serves the intended obligation; a matching identifier alone is insufficient.
- Already completed or cancelled: do not repeat it. Reconcile the parent's other open obligations and the next legitimate milestone. If the parent itself is settled, apply the same check at its parent.
- Blocked or unknown: distinguish what remains unresolved from what is available. Preserve a meaningful re-entry condition; advance an independent authorized branch when useful. Do not treat an absent dependency as permission or a new speculative result as evidence of completion.
- New owner priority: update the active goal and roadmap explicitly; preserve older results under their original conditions. Do not mechanically return to a superseded plan.

Never replace actual source verification with this record. For a stale, missing or contradictory return record, recover the smallest relevant original through Context Engineering or the appropriate state/authority specialist. Preserve unreconciled obligations rather than declaring them completed. Record the current next operation only after this reconciliation.

## 4. Compare before recommending

Compare the best current-branch continuation with the strongest relevant ready main-roadmap obligation at a material decision. If no main action is currently feasible, show the actual blocker and an independent route or the minimum recovery needed. Avoid false choices between a compelling side branch and a deliberately weak main alternative. Compare actual possible contributions and dependencies; use conditional outcomes when evidence is insufficient. Do not invent scores, payoff estimates, mandatory rotation or deadlines. Consider long-term scientific enabling value as well as immediate deliverables. Do not require all possible alternatives to be listed.

A useful diagnostic: if the side mission's result had arrived from another conversation instead of dominating recent discussion, would another extension still be preferred? If not, inspect the contribution and the neglected parent obligation. This is a framing contrast, not a claim of causal counterfactual measurement. An agent's own prior recommendation is not evidence of priority. Repeated "continue" approvals may authorize the scoped sequence without promoting its temporary mission to the global goal. Look for a real owner decision or applicable delegated strategy change before changing the governing priority.

Use the existing trajectory-alignment procedure when several locally useful steps may cumulatively displace the goal. Compare genuine changes in assumptions, knowledge, constraints and consuming obligations. A new report, package or renamed branch is not automatically a new capability. Conversely, open scientific inquiry can legitimately continue without a fixed end. A useful negative result, unanticipated conceptual breakthrough or changed premise may justify a new branch. If it would change the actual goal rather than implement it, make that distinction visible and use the proper authority. Preserve valuable optional questions even when not selected.

Choose CONTINUE, SWITCH or HOLD at the scope of the decision. RETURN and REPLAN are types of next operation, not new permission statuses. Reconsidering a branch does not require selecting it. Do not force HOLD when a safe common action or independent branch is available. If the requested outcome is achieved and no valuable further work is authorized, recommend no further task. Do not make the project longer merely to maintain a plan.

## 5. Bind the user's next-turn response to the proposal

When a recommendation may invite a short "proceed", specify the action, its scope, goal/roadmap relationship and any material choice. If useful in a durable handoff, use a stable proposal ID and the relevant goal and obligation revisions. Distinguish recommended action from optional alternatives and from steps that require separate permission. A clear approval of the recommended proposal authorizes its identified scope under the applicable rules; a broad existing delegation may already suffice. A short reply to a menu with no identified preferred option is not necessarily a selection of every option. Recover the referent or ask a single consequential clarification if needed. If new evidence has invalidated the approved proposal before execution, adapt within delegated scope or obtain the actually required decision; do not execute stale instructions just because the proposal was approved.

Do not store or infer approval from generated text, an assistant's future plan, a tool result, or an old archive alone. An explicit new priority, revocation, or domain gate takes precedence within its applicable scope. Authorization Scope Ledger owns complex multi-approval reconciliation; this reference does not duplicate it.

## 6. Response format and execution handoff

Lead with the useful result. In a consequential recommendation use a compact, task-specific version of:

- **Recommended next:** one exact input/source, operation and expected output/knowledge.
- **Why now:** relation to the current governing objective and unresolved obligation.
- **Mission:** purpose and parent/roadmap position when not evident.
- **Return / alternative:** next parent obligation or the condition to reconsider it; strongest competing branch only if the choice matters.

At an already completed task, stop without fabricating a choice. When execution is requested and feasible, the existing executor or specialist performs the work; the Sentinel is not an extra approval gate. For a fragile handoff, preserve the goal, current branch, pending return frame and actual evidence in the existing context checkpoint. Avoid a separate mandatory ledger, repetitive recitations or copying all prior steps.

## Worked contrasts

**Legitimate exploration versus unnoticed displacement.** A research program has a scheduled cognitive-method question and a useful theorem branch. After the theorem's current obligation is addressed, a further theorem extension becomes possible. If the owner priority remains the method question, compare it now and preserve the extension. If the owner expressly prioritizes open theorem exploration, continue it without a forced return. This contrast is motivated by the prior FSDP transcript audit (F04), which found cumulative scheduling-drift risk, not an established unauthorized departure.

**Blocked verification versus project hold.** A parent validation task needs authentic historical evidence; the evidence is unavailable. A temporary synthetic study returns a useful conditional result. Do not use it to satisfy the missing authentic-data gate. Preserve that gate and reconsider independent research under its own authority. This is motivated by the prior REFLEX audit (X02, retrieved historical report) and RaSeen state-compression case (R01, inspected export). Neither historical record is a current authorization or current state claim.

**Nested detour.** A proof needs a lemma B; the lemma study needs an audit C of a boundary assumption. C reaches its purpose, but B has not yet supplied the lemma. Return to B's current obligation first, rather than marking the parent proof complete or skipping B. If the audit invalidates the lemma's representation, replan B or another valid route; preserve the counterexample.

**Method refinement as the main work.** The user explicitly requests developing an improved reasoning Skill. A validated package is a valid delivery result for that scope; actual behavioral improvement remains a different unverified claim. Do not return to an unrelated scientific question merely because skill work is often a side mission.

**No continuation.** The user asked for a direct solved problem or finished artifact. Deliver it. An attractive optional extension is not automatically an owed task or a reason to invoke the Sentinel.

## Ownership

Context Engineering owns preservation and evolving context; Goal Continuation Sentinel owns the consequential recommendation; Long-Horizon Executor and domain/project owners manage actual roadmap state and execution. Research Frontier Selector chooses among scientific questions within the authorized objective, Adaptive Intellectual Effort selects the operation at a reasoning bottleneck, and Goal Proxy Drift Auditor checks unsupported outcome substitutions. Use only the needed distinct operations. The existing authority and evidence rules remain binding. No background watch, automatic return, native memory control, or demonstrated behavior improvement is established.
