# Dynamic change and rollback protocol

## Conditional event processing

Only react to an event actually supplied or observed in the current authorized task: a changed primary source, new user decision, tool/connection change, repeated route failure, new Skill candidate, or reliable negative outcome. There is no automatic polling, hidden agent, cross-account sync, or permission inheritance.

1. **Lock source:** record event type, exact observed source/version and authority, affected capability, and protected exclusions. An undated or unverified report remains provisional.
2. **Propagate narrowly:** use the capability graph to identify direct owners, and dependent Skills that genuinely consume the changed output. Do not rewrite unrelated catalog entries or protected project policies.
3. **Assess alternatives:** a direct answer, existing owner reference, narrow edit, distinct new Skill, merge or no-op. Ask whether the change alters a *functional input-output operation*, not just terminology.
4. **Evaluate evidence:** structural-validity, author-reported event, actual observed routing, actual task outcome and causal method advantage are separate claims. Preserve harms, adverse examples and positive secondary capabilities.
5. **Choose status:** `NO_CHANGE`, `REVIEW_REFERENCE`, `PROPOSE_REVISION`, `RETEST_ROUTE`, or `HOLD_UNVERIFIED`. A local status is advisory, not a host permission.
6. **If separately authorized and technically available to edit:** preserve the previous file, apply the smallest revision in the named Skill, revalidate and rerun relevant routing/output cases, record version and rollback target. Installation, deletion, publication and external model tests each require their applicable scope and actual host capability.
7. **Stop:** when the decision is supported, return the changed owner, what remains valid, what is unresolved and one next useful action. Do not add review cycles because an archival report can be written.

## Relation semantics

For each capability define `owner`, `consumes` (upstream IDs) and `scope`. A new fact in upstream `A` may require reviewing a downstream consumer `B`; it does not imply that `B` is wrong. Multi-project project-specific authority remains with its named owner. Never treat the dependency graph as a basis to copy private project content automatically.

## Optional local checker

`scripts/impact_map.py --registry path/to/registry.json --event path/to/event.json` produces a JSON list of direct and dependent **review suggestions**; it never writes to source, installs Skills, contacts the network or proves the proposed change beneficial. If no safe executable exists, review the graph conceptually.

Expected minimal registry: `{"capabilities":[{"id":"GP01","owner":"evidence-claim-lineage","consumes":["GP04"]}, ...]}`. Event: `{"event_type":"source_updated","affected":["GP04"],"source":"dated source ref"}`. The caller, not the script, is responsible for verifying the source and the relationship graph.

## Rollback signal

Revert an adopted optional change if it repeatedly activates on unrelated tasks, suppresses correct direct work, fabricates source authority, blocks a legitimate domain owner, causes verified negative transfer or has changed assumptions. Keep the adverse evidence and precise former version; do not erase useful correct outputs generated along the way.
