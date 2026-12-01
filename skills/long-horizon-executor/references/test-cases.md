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
