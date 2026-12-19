---
name: planning-and-task-breakdown
description: 'Plain language: break a large project or specification into ordered, checkable tasks that show what depends on what. Decompose a clear spec or substantial implementation goal into verifiable dependency-aware tasks and safe vertical slices. Use when work is too large to start, order or shared-resource coupling matters, or parallel work could be useful. Keep coupled changes atomic at their actual publication boundary. Do not trigger for obvious mechanical edits, a sufficient existing task list, or simple direct work; preserve actual approval gates.'
---

# Planning and Task Breakdown — v1.1 cumulative reconciliation

## ChatGPT Compatibility Notes

- Use only tools actually available in the current ChatGPT environment. If an instruction mentions Claude Code, Codex CLI, Gemini CLI, MCP, Chrome DevTools MCP, `Glob`, `Grep`, `Read`, `Edit`, `Bash`, or a subagent/persona capability that is unavailable, adapt the workflow to available file, connector, browser, code-execution, or conversational tools.
- Do not claim that code was run, a browser was inspected, a repository was modified, or an external reviewer was invoked unless that actually happened in the current session.
- For repository work, treat uploaded files, connected repository contents, and same-session tool output as the source of truth. If direct access is unavailable, ask for the relevant files or provide a bounded manual checklist.

## Overview

Decompose work into small, verifiable tasks with explicit acceptance criteria. Good task breakdown is the difference between an agent that completes work reliably and one that produces a tangled mess. Prefer a focused implementable and verifiable slice. Do not split a genuinely coupled acceptance or publication unit just to fit a session or file count.

## When to Use

- You have a spec and need to break it into implementable units
- A task feels too large or vague to start
- Work needs to be parallelized across multiple agents or sessions
- You need to communicate scope to a human
- The implementation order isn't obvious

**When NOT to use:** Clear mechanical edits and sufficient existing tasks, even when several files are mechanically touched. A small change with consequential shared invariants may still warrant a focused plan.

## The Planning Process

### Step 1: Enter Plan Mode

For a consequential new plan, begin with a read-only inspection at the necessary scope:

- Read the spec and relevant codebase sections
- Identify existing patterns and conventions
- Map dependencies between components
- Note risks and unknowns

**Do not mutate implementation during a plan-only request.** Return the requested plan artifact; use `tasks/plan.md` and `tasks/todo.md` only if the repository actually adopts those conventions and writing is authorized. For an authorized execution request, continue directly into implementation once the necessary plan is sufficient and actual approval gates are met. Reuse an adequate plan.

### Step 2: Identify the Dependency Graph

Map what depends on what:

```
Database schema
    │
    ├── API models/types
    │       │
    │       ├── API endpoints
    │       │       │
    │       │       └── Frontend API client
    │       │               │
    │       │               └── UI components
    │       │
    │       └── Validation logic
    │
    └── Seed data / migrations
```

Implementation order follows actual dependencies, not a mandatory layer order. Separate dependency precedence from resource contention and atomic visibility. Use [coupled slices and acceptance](references/coupled-slices-and-acceptance.md) when independently green edits may expose an invalid combined state.

### Step 3: Slice Vertically

Instead of building all the database, then all the API, then all the UI — build one complete feature path at a time:

**Bad (horizontal slicing):**
```
Task 1: Build entire database schema
Task 2: Build all API endpoints
Task 3: Build all UI components
Task 4: Connect everything
```

**Good (vertical slicing):**
```
Task 1: User can create an account (schema + API + UI for registration)
Task 2: User can log in (auth schema + API + UI for login)
Task 3: User can create a task (task schema + API + UI for creation)
Task 4: User can view task list (query + API + UI for list view)
```

Each vertical slice delivers working, testable functionality or an explicitly non-live staged dependency. Never publish a partial slice that violates a shared invariant. Stage, verify and activate the entire coupled unit atomically where required; if no feasible cutover or rollback exists, leave the affected publication blocked.

### Step 4: Write Tasks

Each task follows this structure:

```markdown
## Task [N]: [Short descriptive title]

**Description:** One paragraph explaining what this task accomplishes.

**Acceptance criteria:**
- [ ] [Specific, testable condition]
- [ ] [Specific, testable condition]

**Verification:**
- [ ] Tests pass: `npm test -- --grep "feature-name"`
- [ ] Build succeeds: `npm run build`
- [ ] Manual check: [description of what to verify]

**Dependencies:** [Task numbers this depends on, or "None"]

**Files likely touched:**
- `src/path/to/file.ts`
- `tests/path/to/test.ts`

**Estimated scope:** [Small: 1-2 files | Medium: 3-5 files | Large: 5+ files]
```

### Step 5: Order and Checkpoint

Arrange tasks so that:

1. Dependencies are satisfied (build foundation first)
2. Each task leaves the system in a working state
3. Verification checkpoints occur at meaningful acceptance, shared-contract or risk boundaries
4. High-risk tasks are early (fail fast)

Add explicit checkpoints:

```markdown
## Checkpoint: After Tasks 1-3
- [ ] All tests pass
- [ ] Application builds without errors
- [ ] Core user flow works end-to-end
- [ ] Required human review or approval, if applicable, obtained
```

## Task Sizing Guidelines

| Size | Files | Scope | Example |
|------|-------|-------|---------|
| **XS** | 1 | Single function or config change | Add a validation rule |
| **S** | 1-2 | One component or endpoint | Add a new API endpoint |
| **M** | 3-5 | One feature slice | User registration flow |
| **L** | 5-8 | Multi-component feature | Search with filtering and pagination |
| **XL** | 8+ | **Too large — break it down further** | — |

These sizes are orientation, not acceptance thresholds. Split independent implementation work when useful; preserve coupled acceptance and activation. Do not impose fixed session lengths or file-count quotas.

**When to break a task down further:**
- Independently verifiable tasks can be completed or recovered separately
- Acceptance mixes different outcomes or dependencies that can be separated
- Several independent subsystems need no shared publication invariant
- Preserve one atomic unit when partial live activation would break the contract

## Output Files

- **Plan document:** Save the implementation plan to `tasks/plan.md`.
- **Task list:** Save the checklist-style task list to `tasks/todo.md`.

Use these paths only when the actual project and authority adopt them; do not assume a `/build` command or overwrite a live plan or task ledger. Otherwise deliver inline or in the authorized artifact.

## Plan Document Template

```markdown
# Implementation Plan: [Feature/Project Name]

## Overview
[One paragraph summary of what we're building]

## Architecture Decisions
- [Key decision 1 and rationale]
- [Key decision 2 and rationale]

## Task List

### Phase 1: Foundation
- [ ] Task 1: ...
- [ ] Task 2: ...

### Checkpoint: Foundation
- [ ] Tests pass, builds clean

### Phase 2: Core Features
- [ ] Task 3: ...
- [ ] Task 4: ...

### Checkpoint: Core Features
- [ ] End-to-end flow works

### Phase 3: Polish
- [ ] Task 5: ...
- [ ] Task 6: ...

### Checkpoint: Complete
- [ ] All acceptance criteria met
- [ ] Ready for review

## Risks and Mitigations
| Risk | Impact | Mitigation |
|------|--------|------------|
| [Risk] | [High/Med/Low] | [Strategy] |

## Open Questions
- [Question needing human input]
```

## Parallelization Opportunities

When multiple agents or sessions are available:

- **Safe to parallelize:** Independent feature slices, tests for already-implemented features, documentation
- **Must be sequential:** Database migrations, shared state changes, dependency chains
- **Needs coordination:** Features that share an API contract (define the contract first, then parallelize)

## Common Rationalizations

| Rationalization | Reality |
|---|---|
| "I'll figure it out as I go" | That's how you end up with a tangled mess and rework. 10 minutes of planning saves hours. |
| "The tasks are obvious" | Direct work is appropriate if the scope and acceptance really are obvious; inspect material hidden dependencies if they can change the outcome. |
| "Planning is overhead" | Use a plan when dependency or acceptance uncertainty changes execution; do not substitute planning for feasible implementation. |
| "I can hold it all in my head" | Context windows are finite. Written plans survive session boundaries and compaction. |

## Red Flags

- Starting a consequential coupled implementation without resolving its material dependencies
- Tasks that say "implement the feature" without acceptance criteria
- No verification steps in the plan
- All tasks are XL-sized
- No checkpoints between tasks
- Dependency order isn't considered

## Verification

Before starting implementation, confirm:

- [ ] Every task has acceptance criteria
- [ ] Every task has a verification step
- [ ] Task dependencies are identified and ordered correctly
- [ ] Scope follows actual dependency and atomicity needs rather than a file-count quota
- [ ] Checkpoints exist between major phases
- [ ] Actual required approvals are recorded; otherwise the granted reversible scope is clear

## See Also

Acceptance criteria are per-task and answer "did we build the right thing?". They sit on top of the project-wide Definition of Done, the standing bar every task clears before it counts as done. See `references/definition-of-done.md`.
