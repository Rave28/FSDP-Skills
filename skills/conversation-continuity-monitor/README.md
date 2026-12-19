# Conversation Continuity Monitor

<!-- BEGIN GENERATED SKILL GUIDE -->
**Agent reasoning and execution** · 1.0.1-local · Reconciled source

[Read the Skill instructions](SKILL.md) · [Browse all Skills](https://github.com/Rave28/FSDP-Skills/blob/main/README.md#all-skills)

## Use and scope

Plain language: check whether this long conversation risks losing context, report which skills were used, and save a checkpoint before handoff. Use for explicit session-health or Skill-trace requests, conversation-limit concerns, substantive multi-turn projects when requested or configured, consequential milestones, signs of context loss, or impending handoff. Distinguish transcript size, actual platform warnings, and unknown remaining capacity. Coordinate existing context, execution, recovery and Skill-review specialists only when needed. Do not run a full diagnostic for routine standalone questions or claim continuous background monitoring, private reasoning access, or automatic activation on every turn. Early preservation and checkpoint-to-handoff routing. Ownership: monitoring conversation health and checkpoint timing; not recovery of lost content and not task execution.

Use the [Skill instructions](SKILL.md) for the task-specific procedure, applicability, expected deliverables and limitations.

## Example prompt

> Check this conversation's continuity risk and observed Skill activity. Preserve a checkpoint if warranted; report remaining capacity as unknown unless directly supported.

## Installation and evidence

Follow the [installation guide](https://github.com/Rave28/FSDP-Skills/blob/main/docs/INSTALL.md) for `conversation-continuity-monitor`. Use explicit selection for the first trial.

Source status describes repository admission. Consult the Skill and its references for assumptions, validation and result scope.

[References](references) · [Scripts](scripts) · [Repository licensing](https://github.com/Rave28/FSDP-Skills/blob/main/docs/RELEASE.md#licensing-and-disclosure)

## Related Skills

- [Semantic Transformation Integrity](https://github.com/Rave28/FSDP-Skills/blob/main/skills/semantic-transformation-integrity/README.md)
- [Long-Horizon Executor](https://github.com/Rave28/FSDP-Skills/blob/main/skills/long-horizon-executor/README.md)
- [Context Continuity](https://github.com/Rave28/FSDP-Skills/blob/main/skills/context-continuity/README.md)
<!-- END GENERATED SKILL GUIDE -->
