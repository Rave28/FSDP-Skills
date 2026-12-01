# Routing examples: Authorization Scope Ledger

These are **designed examples**, not actual dispatcher tests.

| User request | Route | Reason |
|---|---|---|
| "Reconcile my approvals across three PR tranches; exactly which mutation is still scoped?" | YES | Multiple dated approval events, different action units |
| "One project owner revoked the publishing exception; which downstream actions are affected?" | YES | Revocation lineage with material dependencies |
| "Did a past 'proceed' in account A authorize a new action in account B?" | YES | Cross-account scope history; answer likely no without specific record |
| "Merge this PR under the current Founder rule" | NO by default | Domain project and host permission owners; ledger only if conflicting prior approvals materially matter |
| "Can you access my Gmail now?" | NO | Native connected-app permission/status |
| "Continue the unambiguous research calculation we started" | NO | Routine task continuation, not permission reconciliation |
| "Historical reports disagree on whether a test passed" | NO | `operational-state-reconciler`, possibly domain validator |
| "Who approved what in this entire inaccessible account?" | PARTIAL ONLY | Cannot claim complete access, specify reachable corpus and missing originals |

**Negative-transfer risk:** Turning normal requests into elaborate approval ceremonies. Invoke only where repeated scope changes or conflicts materially affect a consequential action.
