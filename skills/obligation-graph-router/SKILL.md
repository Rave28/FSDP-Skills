---
name: obligation-graph-router
description: 'Plain language: map a complex goal with alternative routes and shared prerequisites to see what is proven, blocked or still open. Represent a substantive decision, proof, implementation or research target whose success depends on nested AND/OR obligations and alternative legitimate routes. Build a typed dependency graph, distinguish evidence from obligation, propagate supported/open/refuted leaf states, and identify viable routes and important blockers without pretending an unchecked condition is satisfied. Use when a simple sequential checklist loses alternative branches or shared prerequisites. Do not trigger for linear task breakdown, routine progress updates, direct solvable proofs, project authority decisions or an automatic certification of a release or experiment.'
---

# Obligation Graph Router — v1.2-local joint-witness and observation-conditioned candidate

## Owned transformation

Translate **interacting logical prerequisites and alternative paths** into a bounded graph of what is required to support one target. AND means all relevant child obligations are jointly needed; OR means at least one *fully admissible sufficient route* is enough. This Skill cannot decide that a domain-specific proof, launch, permission or measurement is valid merely by graph shape.

## Input contract

Take the exact target claim/action, domain owner's necessary and sufficient conditions, admissible route alternatives, source-linked evidence for each leaf, actual permission/protected constraints, and dependency relations. Missing source means unknown, not true. Graph edges must be grounded in an argument or an explicit specification; do not infer dependencies from similar labels.

## Procedure

1. **State the target and domain law.** Identify what would count as satisfaction. Distinguish necessary condition, sufficient route and a merely helpful step; do not mix an AND prerequisite with an OR workaround that changes the target.
2. **Construct a typed graph.** Name `AND` and `OR` nodes with leaf obligations, supporting evidence and their owners. Label cycles as `DEPENDENCY_CYCLE` and require an explicit fixed-point/recursive semantics before claiming propagation. Shared leaf identifiers represent actual shared obligations.

Preserve shared variables, resource limits, time and evidence dependencies where obligations require a common realization. Independent witnesses for existential child claims do not prove a shared feasible witness. Propagate AND support only for the conjunction actually required, including its joint-feasibility or compatibility obligations. If a source/premise changes, revisit only affected leaf conclusions and dependent routes; retain unaffected results. Use `assumption-change-impact` for consequential rederivation and `epistemic-debt-tracker` for accumulated unresolved dependencies only when those distinct outputs are needed. See [joint and revised obligations](references/joint-obligations-w4h.md). When observations must support a common action across unresolved finite alternatives, use its optional minimal-conflict contrast to check whether the offered observations suffice; do not confuse pairwise compatibility with joint feasibility.

3. **Assess leaves conservatively.** Use `SUPPORTED_WITH_SOURCE`, `OPEN`, `REFUTED`, `UNAVAILABLE`, `EXCLUDED` or `NOT_APPLICABLE` with source IDs. A passing file existence check is not evidence of a scientific claim beyond that check.
4. **Propagate only logical support.** An AND node is supported when every required child is supported; an OR node is supported if a valid child route is fully supported. When all options are refuted, mark refuted only if the route inventory is complete. Otherwise retain `OPEN` or `ROUTES_UNVERIFIED`.
5. **Identify alternatives and bottlenecks.** Give an admissible viable path, independent branch and the smallest consequential open set *only when exactness is demonstrated*. Do not claim a globally minimum cut for large/partially known graphs without an exact proof or calculation.
6. **Preserve ownership and permission.** A technically sufficient alternative cannot override human approval, account access, frozen experiment law or domain-specific release controls. Propose a lawful next action; never execute or certify it from the graph alone.

## Output

Provide `target`, `graph_nodes_and_edges`, `node_type`, `evidence_status`, `source_and_owner`, `viable_routes`, `blocking_obligations`, `minimality_scope`, `independent_next_branch`, `next_exact_step`. Read [AND/OR contrasts](references/obligation-contrasts.md) if an alternative route or blocker cut is disputed.

## Nontriggers and overlap

A four-task sequential implementation plan belongs to `planning-and-task-breakdown` or `long-horizon-executor`. `assumption-change-impact` owns changed-premise rederivation; scientific proof and verification remain with specialist theorem owners. This Skill only maps obligations for routing when logical alternatives matter. No mandatory graph for every decision or research question.
