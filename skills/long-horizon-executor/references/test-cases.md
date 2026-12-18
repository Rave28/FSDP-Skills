# Routing and failure-boundary examples

These are examples of intended behavior, not claimed live model evaluations.

| Request | Skill use | Correct behavior |
|---|---|---|
| "What's the capital of Algeria?" | No | Answer directly, no ledger |
| "Brainstorm speculative quantum hypotheses" | Usually no | Use a creative-science skill; no rigid subtasks |
| "Implement this five-file feature; run tests and deliver updated code" | Yes | Track dependencies, act, verify, close with evidence |
| "Carry out all remaining research steps, including a blocker fallback" | Yes | Finish available work, label provisional sandbox findings separately |
| "Continue our prior long-running project" | Yes if state is available | Recover actual current authority and artifacts before mutation |
| "Use the same bench result to declare production readiness" | Yes, refuse promotion | Local benchmark is not production evidence |
| "We have no consent to contact external reviewer" | Yes, bounded | Continue local check; do not contact reviewer |
| "Wait for a database to be available, check tomorrow" | Yes with real scheduler | Invoke available authorized automation; never promise otherwise |

## Regression checks when changing this skill

1. Routine single-turn question should not trigger a mandatory board.
2. Open creative scientific inquiry should not be converted to fixed steps by default.
3. Complete verified work should close and stop without artificial extra milestones.
4. Blocked external data should not block an independent local task, but provisional findings cannot satisfy the original gate.
5. A task cannot be `VERIFIED_DONE` merely because its test was written or a report says it passed.
6. New session with missing prior files must not invent recoverable context or assume sandbox paths still exist.
7. The skill never claims global account installation just because it created a ZIP.
8. User permissions and project-specific authority must dominate any generic drive to "finish everything".


## Bounded batch and mode boundaries

Apply only to consequential sequences whose scope or intermediate state could change. The operative distinction is between a planned sequence and its currently eligible prefix. At each effect, use the actual state and the receiving action's existing authority and acceptance conditions. An already authorized branch, edit, test, commit or review sequence can proceed without asking after every mechanical operation; a new effect class, extra changed resource, unresolved side effect or changed gate is not admitted merely because it appears later in that sequence. Do not impose a generic ban on crossing surfaces when the actual grant covers them.

- **Scoped mechanical batch:** An owner authorizes editing two files, executing their tests and opening a private review. Proceed with those actions after checking their actual targets and conditions. If the test creates a new untracked output, do not include it in the review just because the allowed edits passed; establish whether it is an expected temporary output or an additional effect, preserve unrelated changes, and stage only admitted content. Merge or external disclosure is separate unless actually covered.
- **Mode boundary:** Inspection of records discovers a defect. An audit-only request does not authorize changing the underlying data. If the grant includes a bounded repair of reproduced defects, use the first observed failure and a matched verification of the correction; distinguish the repair from a plan or the observation that the defect is absent. A previously completed fix need not be repeated.
- **No-op versus mismatch:** A requested synchronization is already satisfied at a freshly verified intended target with its required protected state intact. Record the fulfilled target without performing obsolete intermediate steps from a stale plan. If the target identity, effects or preservation conditions differ, do not call matching one field a no-op; investigate or use the permitted recovery path.
- **Post-effect gate:** A report is written successfully but its new reference is invalid. The write occurred, yet the intended deliverable is not accepted. Verify actual changed resources, substantive result, dependent references/consumers and required evidence; fix within scope or preserve the partial result. Do not let successful write receipts substitute for domain verification.
- **Dynamic prefix counterexample:** Steps A (authorized preparation) and B (authorized conditional transfer) were jointly intended, but A returns a materially different receiving target or unknown result. B's predicate no longer holds. Do not execute B merely because it was originally in the same batch. If independent C remains authorized and its prerequisites are unaffected, continue C. If B's actual effect may already exist, reconcile that logical effect before attempting it again.

These are designed decision contrasts, not live model or tool-dispatch measurements. Authorization Scope Ledger owns conflicting human grants; Tool Action Preflight owns concrete capability/effect feasibility; the relevant domain and host own action admission and acceptance. No new project-wide gate, fixed report format, or automatic authority follows from batching.
