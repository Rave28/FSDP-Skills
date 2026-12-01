# Routing contrasts (designed examples, not model-test outcomes)

| User request | Intended owner | Why |
|---|---|---|
| Compare 12 dated incidents across three Projects and extract failures that repeat independently | This Skill | Cross-project mechanism extraction |
| Find what we learned from two separate attempts to transfer a research result | This Skill | Conditional failure transfer |
| My application crashes with this traceback | Debugging specialist | One current error |
| Did ChatGPT really invoke the required Skill on this turn? | `skillcoach` | Process observation |
| Why is `skill-alpha` overtriggering? | `skill-optimizer` | Specific Skill diagnostic |
| Which conflicting handoff says the current phase is active? | Operational-state/domain owner | Current status, not general failure |
| Are the conclusions in these three copied reports scientifically valid? | Claim lineage/domain verifier | Claim support, not failure mining |
| Improve one named Skill based on an already accepted correction | `skill-creator` | Clear build request, not cross-project survey |

Avoid requiring two Skills merely to validate that this Skill was selected. Apply a secondary owner only when it has a distinct needed output.
