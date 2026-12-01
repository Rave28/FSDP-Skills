# Routing examples: Tool Contract Drift Diff

These are **designed examples**, not model-run evaluations.

| Request | Route | Why |
|---|---|---|
| "Our old MCP action used field X; current connector rejects it; map the breaking change" | YES | Two documented contracts and consequential workflow difference |
| "Our FSDP handoff says Codex is installed but this session has no Codex tool; what actually changed?" | YES (possibly CURRENT_UNKNOWN) | Host/version capability comparison, avoid false removal inference |
| "Compare API tool schemas between two agents before transferring a workflow" | YES | Cross-environment contract delta |
| "Why does this one fresh API request fail?" | NO | Ordinary debugging/tool docs until old/current difference established |
| "What is the current weather?" | NO | Current utility action, no contract history |
| "Install a plugin for me" | NO | Host installation/permission owner, not diff auditor |
| "The skill named X has two versions; which is the canonical owner?" | NO | `skill-library-governor` |
| "Does our repo have a supported migration path to current library API?" | CONDITIONAL | `source-driven-development` primarily; use diff only for explicit old/new contract comparison |

**Negative-transfer risk:** When the Skill activates on every ordinary tool call, it adds busywork and may confuse host declarations with runtime permission. Narrow to material old/current differences.
