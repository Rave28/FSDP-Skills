---
name: using-agent-skills
description: 'Plain language: choose which agent skill to use for a task, or how to combine several skills. Select and apply available Agent Skills by the concrete requested transformation, including explicit named Skill requests and ambiguous cross-domain routing. Use when choosing among overlapping Skills, resolving availability or jointly compatible multi-owner composition, or setting up a task that needs specialized guidance. Do not insert a separate routing pass before an ordinary direct answer or override host-mandated selection, project authority, or a named applicable specialist.'
---

# Using Agent Skills — v1.6-local compatible composition candidate

## Select for the requested outcome

Respect the host's mandatory Skill-selection rules and the user's explicit named requests. This Skill is guidance for selecting work, not a dispatcher, new authority layer, or replacement for the applicable specialist. If the current task is clear and no Skill matches, answer directly; do not inventory the whole library merely to start a conversation. If a Skill matches, use the supported invocation/read workflow before proceeding as required by the host. Do not claim a peer was invoked simply because its name appeared in the catalog or its method was used directly.

Identify the actual input-to-output transformation: prove a result, construct a mechanism, recover evidence, refine prose, repair a specific system, or execute a scoped workflow. Prefer the specific owner for that transformation over a broad generalist. Check negative triggers and user exclusions as well as topic similarity. Distinguish explicit requests, permitted optional methods, and mandatory project rules. If a named Skill is inaccessible, report that limitation, use a supported equivalent or direct reasoning where lawful, and keep the named invocation unverified. Do not silently replace an explicitly required process with a different one.

## Compose only for a real residual dependency

A task may have several legitimate owners for distinct subproblems. Start with the primary deliverable. Add a complementary Skill only when a concrete output, format, test, domain constraint, or unresolved inference requires its separate operation. Reuse the upstream result if its premises, evidence and property already suffice; do not rerun the producing workflow. If two Skills describe the same action, perform it once at the necessary scope. Honor applicable artifact-specific and project-specific requirements; no instruction here waives them.

Do not infer joint feasibility from separately plausible outputs, confuse an observation with an intervention, or transfer a result to a changed assumption without a sound bridge. Consult [selection and composition cases](references/selection-and-composition-w4f.md) for routing collisions and dependency examples. For ordinary engineering lifecycle work, use the [engineering phase guide](references/engineering-phase-guide-w4f.md) only when needed. A lifecycle is not a compulsory sequence for every request.

## Handle ambiguity and host limits

Use only actual available tools, sources and permissions. Verify exact Skill identity and accessible instructions before relying on version-sensitive procedures. Distinguish available metadata, retrieved instructions, actual applied operations and checked outcomes. A Skill reference to an agent, connector, script or tool is not proof of access or execution. A fresh-context or cross-model review is real only if it actually happened; roleplay is not independent evidence.

State consequential assumptions. Resolve uncertainty from current sources and the user's constraints. For reversible choices, proceed under an explicit reasonable assumption or provide a conditional result; ask only when an essential input or authorization is missing. Do not guess through a consequential authority, privacy, safety or destructive-change conflict. Preserve legitimate objections, propose alternatives, and avoid unrelated edits. Favor appropriate simplicity, not suppression of useful creative alternatives or a fixed line-count or cost rule.

## Choose interaction mode from the requested operation

For real multi-capability tasks, distinguish: a primary owner consuming a specialist's result (retained control); a genuine handoff of conversation/control to a separately available agent; a deterministic tool operation; and independent parallel work with no shared pending dependency. These are execution choices, not invented runtime capabilities. Choose the smallest lawful pattern that satisfies the output. Do not transfer control when a bounded answer or artifact suffices; do not serialize independent branches without a reason. Use an actual exposed agent/tool action only when available and authorized; role-play is not delegation. Preserve a user's explicitly required specialist rather than silently substituting.

When a downstream operation relies on a tool or Skill result, name the consumed artifact/claim, current version, required property and unresolved constraint. Accept the result once when the consumer's assumptions are met; do not replay its full producer process. If several tools return differing identities, units, evidence status or execution receipts, reconcile only the affected inputs before downstream mutation. The Adaptive Frontier Orchestrator owns substantive dependency execution, Environment Capability Engineer owns lawful missing-tool substitutes, and Tool Action Preflight owns uncertain specific external actions. No compulsory routing record for ordinary direct work. See [bounded composition choices](references/bounded-composition-choices.md) for practical cross-tool examples.

## Deliver the actual work

Use the requested acceptance criterion and the relevant domain checks. The bundled [Definition of Done](references/definition-of-done.md) applies to engineering changes when the project actually adopts that gate; its release or runtime checks do not govern a mathematical proof, draft, packaging-only task or every direct answer. Report the evidence actually obtained and distinguish a conditional result, draft, verified behavior and release. Do not invent extra stages, agents, approval or completed work. If a genuine cross-library ownership conflict persists, route that bounded question to Skill Library Governor; use Skill Optimizer for diagnostics and SkillCoach for concrete trace coaching only when requested or substantively necessary. No mandatory meta-review.


## Selective cross-domain composition contrasts

Use [portfolio routing contrasts](references/portfolio-routing-contrasts.md) when a practical or creative task has plausible competing owners. Select the requested transformation, not the most similar topic. The cases are concrete ownership examples, not a rule-based native dispatcher. Reuse an already verified upstream output, bind only the material dependency, and keep local deterministic checks separate from actual external action or live agent transfer. Do not select the whole portfolio for a direct task; avoid mandatory handoff paperwork.

## Optional v1.4: live work routing and recovery

When a changed priority, result or available resource alters a multi-owner workflow, derive the remaining transformations from the independently established current deliverable, not the last proposed Skill stack. Reuse a sufficient checked result only for its actual consumer contract. Distinguish planned, read, resource-available, applied and executed observations. Defer only the affected route, preserve independent work, and do not let availability, repeated success or historical cues determine the goal. Read [live work routing](references/live-work-routing.md) for the bounded composition protocol and concrete recovery contrasts. Use existing Context Engineering, Goal Continuation Sentinel, Long-Horizon Executor and their optional workfront check only for the distinct needed operations; no new dispatcher or mandatory meta-pass. Preserve host selection requirements and actual authority.


## Optional v1.5: jointly compatible operation choices

When several consumer needs have overlapping or competing operation offers, first bind current intent, required outputs, mandatory reads/applications and shared inputs independently. Admit checked reuse through the existing consumer owner; compare the offered compositions as a whole, not isolated plausible routes. Coalesce a genuinely multi-output operation once, preserve distinct useful methods and required fresh checks, reject mismatched shared identities, and do not infer execution from a planned result or an observed Skill read. An unresolved dependency blocks only its affected route; a newly discovered need changes the relevant offers rather than requiring a restart. Read [compatible composition contract](references/compatible-composition.md) and optionally run `python -B scripts/composition_frontier.py examples/composition.json examples/composition-observations.json --plan-sha256 PIN`. This bounded helper compares explicitly reviewed local alternatives and checked reuse; it is not a semantic matcher, native dispatcher, authority, or task scheduler. Preserve host-mandated Skill selection and invocation timing; use direct sufficient work without a helper when appropriate.

When resuming across viable alternatives, check which inputs a common action would actually consume. For a byte-based decision compare the checked payload of each named input. When source selection matters, compare its admitted provider too. Use the optional `--bind-run-inputs` result described in the [composition contract](references/compatible-composition.md). Continue independent work while resolving only the affected choice.
