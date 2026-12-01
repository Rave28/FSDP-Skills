# Capability and permission cases (design examples; not live tests)

| Request | Evidence | Correct preflight | Nonclaim |
|---|---|---|---|
| Run Codex from a historical handoff | Old CLI path only; current host has no exposed Codex executor | `TOOL_UNAVAILABLE`, identify missing callable surface | Historical path is not current availability |
| Create GitHub issue with connected API | Tool exposed, write permission not yet established | `UNRESOLVED` or `SPECIFIC_APPROVAL_REQUIRED` according to actual permission evidence | Availability is not write approval |
| Summarize a supplied paragraph | No external action necessary | `DIRECT_NONTRIGGER` | Do not create a preflight card |
| Compare two versions of MCP action schema | Both old/current contracts supplied | Route to `tool-contract-drift-diff` | This is not action feasibility |
| Schedule daily monitoring without a scheduler action | No host scheduling call made | `TOOL_UNAVAILABLE` or supported opt-in suggestion | Do not claim automation was created |

Always distinguish declared interface, current callable function, credentials, actual permission, approved scope and observed result. Host enforcement remains authoritative.
