# Optional structured return checker

Use `python -B scripts/check_return.py examples/nested-return.json` only when a source-grounded explicit mission snapshot is already useful. The natural-language recommendation procedure works without this helper. Do not create records or fabricate their contents just to run a tool.

## Exact declared model

This standard-library, read-only helper handles one project and one coherent declared snapshot with multiple goal roots, a forest of parent-linked temporary missions, and a single currently focused mission. It checks structural binding and reports immediate-to-outer return frames and candidate mismatches. It never executes, ranks scientific value, authenticates sources, verifies authority, decides completion, monitors background events, or writes a state store. It does not cover arbitrary shared dependency DAGs, coupled schedules, cross-project transfers, or changes of ownership between missions: use the existing context, authority and execution owners for those. A valid snapshot may still omit important work or be factually wrong.

The input is UTF-8 JSON, at most 2 MiB, no duplicate keys or non-finite constants. Each map has at most 512 records, strings are nonblank and at most 2048 characters. Unknown fields, invalid enumerated states, dangling mandatory links and cycles are invalid. The current proposal may contain a stale or unknown ID; that is a diagnostic mismatch rather than a malformed JSON schema. All input schemas and graph invariants are validated before diagnosing mismatches, so a malformed contract cannot be masked by a stale proposal.

| Field | Required value |
| --- | --- |
| schema_version | integer 1 (not Boolean) |
| project_id, roadmap_revision | exact logical identifiers of the supplied current project/plan |
| goals | nonempty map: goal ID -> {revision, state, source} |
| missions | nonempty map: mission ID -> {goal, role, parent, source, exit_condition, exit_state, return_to} |
| obligations | map, possibly empty: obligation ID -> {mission, revision, state, replacement, evidence} |
| focus | existing mission ID whose continuation is being considered |
| proposal | null or {id, project_id, roadmap_revision, goal, goal_revision, mission, kind, obligation, obligation_revision} |

`source` and `evidence` are source locators or explicit supplied-record provenance, not authenticated evidence. Do not invent source locators. `goal.state` is CURRENT, DEFERRED, CLOSED or UNKNOWN. Mission `role` is MAIN, ENABLING, EXPLORATORY, SIDE, REPAIR or REFINEMENT. A role does not determine permanence. A standing root has parent, exit_condition, exit_state and return_to all null; independent roots may share a goal. A temporary mission has an existing parent in the same goal, nonblank exit_condition and exit_state OPEN, REACHED or UNKNOWN. Its `return_to` is {obligation, revision_at_capture, state_at_capture, goal_revision_at_capture, roadmap_revision_at_capture, capture_source}; obligation must name a retained record of its immediate parent. The capture is the original entry or the last explicitly reconciled return binding; state_at_capture is a non-SUPERSEDED obligation state and capture_source identifies that actual record. Keep earlier bindings in the existing history when explicitly rebasing the live frame after review. Never rebase merely to suppress a diagnostic. Removing historical records or moving them across missions is outside this simple helper and requires reconciliation first.

Obligation `state` is READY (declared feasible), BLOCKED, DONE, CANCELLED, SUPERSEDED or UNKNOWN. `replacement` is null except for SUPERSEDED, when it must reference an obligation of the same mission. Retain old IDs when superseding them; parent and replacement graphs must be acyclic. A READY claim must come from the actual plan owner's prerequisites and scope; the helper cannot infer readiness from existence. `proposal.kind` is one of the mission roles or RETURN or REPLAN. Every proposal names a declared obligation; a REPLAN can point to a ready planning obligation rather than an unready execution task. A proposal is not an authorization.

## Report and use

For each temporary frame on the focus-to-root path, resolve the captured obligation along the declared replacement chain to its current terminal record. The report gives that chain, resolved ID/revision/state, immediate parent, changed captured bindings, and other declared ready obligations in that parent. It does not automatically rewrite the historical return address. A changed revision, state or replacement triggers review even when the current proposal matches it exactly. A completed/cancelled return target calls for reconciliation at exit or when its state changes; a blocked or unknown target remains unresolved. An unchanged expected blocker during an OPEN detour is not itself a repeated review trigger. On reaching the exit boundary, re-evaluate unresolved readiness. The helper does not automatically skip an intermediate parent; choose an explicit lawful transfer/park/supersession through the actual roadmap owner before changing a nested return path.

A RETURN candidate must refer to the immediate parent's resolved READY obligation and current project, roadmap, goal and obligation revisions. An early return may be legitimate; review it rather than assume it is forbidden. A non-RETURN proposal is permitted structurally but flagged for comparison when a focus or ancestor return needs review (e.g., exit reached, changed binding, unresolved return at exit or deferred goal). An exact RETURN proposal addresses the immediate frame's reached-exit flag only, not other changes or ancestor conditions. This is a review prompt, not a mandatory switch, not closure or actual return. A closed goal yields a mismatch; a deferred or unknown goal needs review. A new owner priority can justify an updated snapshot. `ready_root_obligations` lists declared ready obligations of CURRENT goals at standing roots; it is neither a ranking nor evidence of independence, authorization or completeness.

| Status | Exit | Meaning |
| --- | --- | --- |
| STRUCTURAL_MATCH | 0 | Supplied proposal matches declared current identifiers, readiness and return structure; no flagged review condition under these rules. |
| NO_PROPOSAL | 0 | No proposed action and no flagged return review; not a completion claim. |
| REVIEW_REQUIRED | 1 | One or more review conditions; may continue a justified independent or exploratory action after source-based reasoning. |
| DECLARED_MISMATCH | 1 | Proposal conflicts with declared bindings or readiness; reconcile before relying on it. |
| INVALID_INPUT | 2 | Malformed or unsupported contract. |

Every successful report states authority_verified, semantic_alignment_verified, source_truth_verified and best_action_selected as false. The checker neither resolves a semantic priority conflict nor tells the agent to stop other work. It checks records supplied in this invocation only. It emits logical identifiers and diagnostics, so keep sensitive details out of identifiers. No network, writes, model calls, credential access or installation.

## Mechanical guarantee and limits

For a validated contract, parent and supersession links are single-successor acyclic relations on finite sets, so traversal terminates. Each retained return frame refers to an obligation in its immediate parent and each replacement preserves that declared owner. Thus the resolved obligation cannot silently migrate to a different mission. A RETURN proposal with STRUCTURAL_MATCH necessarily references that immediate parent's READY terminal obligation at the declared current revisions, and there is no outstanding flagged ancestor or changed-binding review under the implemented rules. This follows by validation, traversal and explicit comparisons, not by observing the real project. False or incomplete declarations can pass, and semantic equivalence across revisions is not established. Treat this tool as a narrow error detector, not a permission or intent oracle.
