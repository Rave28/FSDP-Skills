---
name: spec-driven-development
description: 'Plain language: write clear requirements and acceptance criteria before building something ambiguous, critical, or safety-sensitive. Specify or audit requirements, acceptance criteria and critical stateful safety, response, fairness and refinement obligations before substantial ambiguous or critical implementation. Use the finite-trace bridge only for a supplied or faithfully derived finite model. Use interview-me for consequential missing intent; do not require a new spec for clear mechanical changes or implement a read-only audit. Preserve actual approval gates.'
---

# Spec-Driven Development

## ChatGPT Compatibility Notes

- Use only tools actually available in the current ChatGPT environment. If an instruction mentions Claude Code, Codex CLI, Gemini CLI, MCP, Chrome DevTools MCP, `Glob`, `Grep`, `Read`, `Edit`, `Bash`, or a subagent/persona capability that is unavailable, adapt the workflow to available file, connector, browser, code-execution, or conversational tools.
- Do not claim that code was run, a browser was inspected, a repository was modified, or an external reviewer was invoked unless that actually happened in the current session.
- For repository work, treat uploaded files, connected repository contents, and same-session tool output as the source of truth. If direct access is unavailable, ask for the relevant files or provide a bounded manual checklist.

## Overview

Write a structured specification before writing any code. The spec is the shared source of truth between you and the human engineer — it defines what we're building, why, and how we'll know it's done. Code without a spec is guessing.

## When to Use

- Starting a new project or feature
- Requirements are ambiguous or incomplete
- The change touches multiple files or modules
- You're about to make an architectural decision
- The change has a material specification, acceptance or stateful-behavior risk

**When NOT to use:** Single-line fixes, typo corrections, or changes where requirements are unambiguous and self-contained.

## The Gated Workflow

Spec-driven development has four useful phases. Validate each at the scope required by the change; separate human approval is required where project policy, user direction, tool requirements or a consequential action boundary requires it. Within authorized reversible scope, state reasonable assumptions and continue. Never waive an actual approval. A read-only specification audit stops at its requested findings and does not authorize implementation.

```
SPECIFY -> PLAN -> TASKS -> IMPLEMENT
  applicable checks and actual approval gates
```

### Phase 1: Specify

Start with the intended outcome. Clarify only material missing constraints that change the result or require a user decision; otherwise state reasonable assumptions and continue.

**Surface assumptions immediately.** Before writing any spec content, list what you're assuming:

```
ASSUMPTIONS I'M MAKING:
1. This is a web application (not native mobile)
2. Authentication uses session-based cookies (not JWT)
3. The database is PostgreSQL (based on existing Prisma schema)
4. We're targeting modern browsers only (no IE11)
→ Correct me now or I'll proceed with these.
```

Don't silently fill in ambiguous requirements. The spec's entire purpose is to surface misunderstandings *before* code gets written — assumptions are the most dangerous form of misunderstanding.

**Write a spec document covering these six core areas:**

1. **Objective** — What are we building and why? Who is the user? What does success look like?

2. **Commands** — Full executable commands with flags, not just tool names.
   ```
   Build: npm run build
   Test: npm test -- --coverage
   Lint: npm run lint --fix
   Dev: npm run dev
   ```

3. **Project Structure** — Where source code lives, where tests go, where docs belong.
   ```
   src/           → Application source code
   src/components → React components
   src/lib        → Shared utilities
   tests/         → Unit and integration tests
   e2e/           → End-to-end tests
   docs/          → Documentation
   ```

4. **Code Style** — One real code snippet showing your style beats three paragraphs describing it. Include naming conventions, formatting rules, and examples of good output.

5. **Testing Strategy** — What framework, where tests live, coverage expectations, which test levels for which concerns.

6. **Boundaries** — Three-tier system:
   - **Always do:** Run tests before commits, follow naming conventions, validate inputs
   - **Ask first:** Database schema changes, adding dependencies, changing CI config
   - **Never do:** Commit secrets, edit vendor directories, remove failing tests without approval

**Spec template:**

```markdown
# Spec: [Project/Feature Name]

## Objective
[What we're building and why. User stories or acceptance criteria.]

## Tech Stack
[Framework, language, key dependencies with versions]

## Commands
[Build, test, lint, dev — full commands]

## Project Structure
[Directory layout with descriptions]

## Code Style
[Example snippet + key conventions]

## Testing Strategy
[Framework, test locations, coverage requirements, test levels]

## Boundaries
- Always: [...]
- Ask first: [...]
- Never: [...]

## Success Criteria
[How we'll know this is done — specific, testable conditions]

## Open Questions
[Anything unresolved that needs human input]
```

**Reframe instructions as success criteria.** When receiving vague requirements, translate them into concrete conditions:

```
REQUIREMENT: "Make the dashboard faster"

REFRAMED SUCCESS CRITERIA:
- Dashboard LCP < 2.5s on 4G connection
- Initial data load completes in < 500ms
- No layout shift during load (CLS < 0.1)
→ Are these the right targets?
```

This lets you loop, retry, and problem-solve toward a clear goal rather than guessing what "faster" means.

### Phase 2: Plan

With the validated spec, generate a technical implementation plan:

1. Identify the major components and their dependencies
2. Determine the implementation order (what must be built first)
3. Note risks and mitigation strategies
4. Identify what can be built in parallel vs. what must be sequential
5. Define verification checkpoints between phases

> Follow `planning-and-task-breakdown` for the dependency-graph mapping and vertical-slicing mechanics behind these steps; it is the canonical source. The bullets above are a lightweight summary; if they ever diverge, `planning-and-task-breakdown` takes precedence.
>
> **Output convention:** Use `tasks/plan.md` and `tasks/todo.md` when the actual repository adopts that convention and writing is authorized. Otherwise use the requested artifact or inline plan; do not assume `/plan` or `/build` exists.

The plan should be reviewable: the human should be able to read it and say "yes, that's the right approach" or "no, change X."

### Phase 3: Tasks

Break the plan into discrete, implementable tasks:

- Each task should be completable in a single focused session
- Each task has explicit acceptance criteria
- Each task includes a verification step (test, build, manual check)
- Tasks are ordered by dependency, not by perceived importance
- Prefer focused verifiable slices; choose file scope by the actual dependency and atomicity needs, not a hard file-count quota

> Follow `planning-and-task-breakdown` for the full task-sizing and dependency-ordering mechanics; it is the canonical source. The template below is a lightweight inline form; if they ever diverge, `planning-and-task-breakdown` takes precedence.

**Task template:**
```markdown
- [ ] Task: [Description]
  - Acceptance: [What must be true when done]
  - Verify: [How to confirm — test command, build, manual check]
  - Files: [Which files will be touched]
```

### Phase 4: Implement

For authorized implementation, execute in dependency order; use incremental-implementation and test-driven-development where applicable. Independent tasks may proceed without serializing unrelated work when the actual environment supports it. Use context-engineering only when a substantive context-selection dependency remains; resolve actual Skill identities rather than assuming filesystem paths.

## Keeping the Spec Alive

The spec is a living document, not a one-time artifact:

- **Update when decisions change** — If you discover the data model needs to change, update the spec first, then implement.
- **Update when scope changes** — Features added or cut should be reflected in the spec.
- **Commit the spec** — The spec belongs in version control alongside the code.
- **Reference the spec in PRs** — Link back to the spec section that each PR implements.

## Common Rationalizations

| Rationalization | Reality |
|---|---|
| "This is simple, I don't need a spec" | Simple tasks don't need *long* specs, but they still need acceptance criteria. A two-line spec is fine. |
| "I'll write the spec after I code it" | That's documentation, not specification. The spec's value is in forcing clarity *before* code. |
| "The spec will slow us down" | A 15-minute spec prevents hours of rework. Waterfall in 15 minutes beats debugging in 15 hours. |
| "Requirements will change anyway" | That's why the spec is a living document. An outdated spec is still better than no spec. |
| "The user knows what they want" | Even clear requests have implicit assumptions. The spec surfaces those assumptions. |

## Red Flags

- Starting to write code without any written requirements
- Asking "should I just start building?" before clarifying what "done" means
- Implementing features not mentioned in any spec or task list
- Making architectural decisions without documenting them
- Skipping the spec because "it's obvious what to build"

## Verification

Before proceeding to implementation, confirm:

- [ ] The spec covers all six core areas
- [ ] Actually required human approvals are recorded; otherwise the granted reversible scope and material assumptions are explicit
- [ ] Success criteria are specific and testable
- [ ] Boundaries (Always/Ask First/Never) are defined
- [ ] The spec is retained in the requested format and authorized destination; repository persistence only where applicable


## Optional semantic verification for critical stateful behavior (v1.1 candidate)

Use this extension selectively when ordinary acceptance tests or a locally correct implementation may still fail the intended safety or progress outcome. Do not require a formal transition system for routine feature work. Preserve the existing specification, review and implementation gates above.

1. Bind the intended outcome independently of the written acceptance property. Define the state, initial states, transition/event meaning, environment choices, object/request identity, observation map, terminal/deadlock meaning, and allowed stuttering. Separate the model universe from the behavior of one implementation. Never treat a missing trigger as proof of usefulness.
2. Write safety (what must never occur) and progress (what must eventually occur) separately. Preserve request identities, multiplicities, correlation, response timing and quantifiers. A coalescing response bit is not an exactly-once or queue-count monitor; extend the state if multiplicity matters. Give both the implication from written spec to intent and its reverse, or a trace witnessing the failed implication. Check nonempty admitted behavior and trigger reachability before calling an implication meaningful.
3. Audit fairness as an assumption about an identified scheduler/environment mechanism, not a desired result restated as an assumption. Test the conclusion with/without it and distinguish qualitative recurrence from bounded recurrence. Deadlock, termination, retries, and hidden infinite steps must have explicit semantics. Do not infer a finite time guarantee from eventual response alone. If bounded justice is warranted, inspect reachable/co-reachable pending SCCs; every cyclic pending SCC under a valid qualitative response misses a justice event group. A bound on that group's recurrence constrains residence in the SCC. Use the condensation DAG to bound the response delay; check existence of a bounded-justice trace separately. See [finite trace contract](references/finite-trace-contract.md) and [derivations](references/semantic-verification.md).
4. For refinement, check initial mapping, local transition mapping and every important visible event; if silent stutter is allowed, separately rule out infinite hidden delay and verify fairness transfer. Recheck intent on the projected implementation. The formal-proof-meaning-auditor owns the deeper entailment/axiom audit when there is an actual proof-assistant theorem. This extension does not prove the correspondence between a supplied finite graph and live code, or synthesize a strategy guaranteeing progress against an adversarial environment.
5. When the finite contract matches, use `python scripts/temporal_bridge.py MODEL.json` (or append a WITNESS.json to replay a lasso) and optionally `python scripts/refinement_map.py MAP.json`. Read the contract first. Return exact scope and counterexamples or scoped holds; `NO_ADMITTED_TRACE` is vacuity/inconsistent assumptions, `SEARCH_LIMIT` is unresolved, not proof. A positive check concerns the supplied finite model, not implementation conformance, WCAG, deployment readiness or scientific/model uplift. For other formalisms use the appropriate native checker and claim-specific validation. Preserve original evidence and protected evaluations.

Examples: [aggregate response](examples/aggregate-response.json), [bounded progress](examples/bounded-progress.json), [hidden stutter](examples/hidden-stutter.json). [Research anchors and negative cases](references/sources-and-scope.md).

## Optional report-bound acceptance predicate (HXSK-D09-r1-local candidate)

When a consequential checker can complete successfully while reporting a violation, bind the declared acceptance predicate to the actual current complete report, not the exit code alone. Use [report-bound quality predicate](references/report-bound-quality-predicate.md) for the bounded worked case. Preserve checker-specific exit semantics, independently admitted rule, threshold, scope, revision and coverage; distinguish observed violation from failed, missing, malformed or stale evidence. Use an adequate existing domain verifier or direct inspection instead when sufficient. Do not invent a quality threshold, introduce a mandatory extra gate, or treat report consistency as scanner correctness, authorization or release readiness.
