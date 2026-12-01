# Engineering context patterns

Adapt the original coding-context workflow without requiring a universal agent setup.

## Load by purpose, not merely recency

- Governing project and user constraints: applicable rules, authorization, protected boundaries and actual target.
- Feature specification: relevant acceptance behavior, contracts, architecture and deliberate exceptions.
- Implementation: inspect the actual files to be changed, callers, dependencies, types and relevant tests. Reuse an established pattern only if it fits the target. Current code establishes the observed implementation, not whether it should be changed.
- Iteration evidence: exact failing assertion, stack frames, relevant inputs and revision. Do not omit the preceding event or state if it caused the failure.
- History: retain the decision and source behind a surviving rule. Reopen the source if a compressed note is insufficient.

A project-rule file such as AGENTS.md, CLAUDE.md or another host-supported equivalent can carry stable conventions. Check the actual host's loading rules; a filename alone does not prove a rule is active. Include verified build/test commands, architecture constraints, conventions and a representative code pattern. Do not invent toolchain versions, dependencies, paths or commands. Keep secrets out of context and rules. Do not mutate rules merely because a task would benefit from more context.

## Selective include example

For an email-validation feature, load the requested API behavior, actual endpoint, current validation utility, relevant request/response schema, and error-handling tests. Do not include the entire billing architecture unless an actual dependency requires it. If the requirement and deployed API conflict, distinguish observed behavior from target behavior, identify affected clients, and select a reversible scope or seek a decision where authorization is genuinely missing.

For a major task switch, reset the active problem representation, not necessarily the session. Save the exact current revision, completed checks, missing dependencies and unresolved choices if they matter to return. A new session with copied notes is not proof of independent evaluation or identical information exposure. Re-read any relevant source changed since the note.

## Context adequacy

Too little context can hide a relevant constraint; too much can obscure the target. Judge the selected context by whether its actual distinctions support the task, not fixed word/line counts. On a failing output, identify the missing or stale premise and recover the specific evidence before repeating the whole workflow. Retain precise alternative interpretations where the source does not settle them. For a requested formal comparison, record the actual information supplied to each arm rather than silently giving one condition richer context.
