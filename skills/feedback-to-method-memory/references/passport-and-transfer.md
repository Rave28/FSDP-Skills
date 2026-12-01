# Operation passport template

- **Context and source:** Task, report date, exact supplied feedback or observation, accessible locator
- **Trigger:** Observable task condition, not a vague subject keyword
- **Changed operation:** What to do differently and why it could matter
- **Supported consequence:** Actual observed outcome, user report, or open hypothesis, clearly typed
- **Invariant across domains:** What must remain true when transferring
- **Failure boundary:** Countercase or setting where the cue may harm output
- **Owner:** One existing Skill, project overlay, or `UNASSIGNED`
- **Decision:** `KEEP_REFERENCE|PROPOSE_NARROW_EDIT|REVISIT_WITH_EVIDENCE|NO_GENERALIZATION`
- **Persistence:** `NOT_SAVED` by default; only report saved after an actual authorized write

Design examples: Multiple independently dated tool-auth failures may suggest “verify host callable tool and connection before promising execution”; one correction to a poem's meter usually suggests a task-specific literary revision, not a cross-domain mandatory rule. These are illustrations, not measured Skill benefits.
