# Data Quality and Integration

<!-- BEGIN GENERATED SKILL GUIDE -->
**Software engineering** · 1.2.1-local · Reconciled source

[Read the Skill instructions](SKILL.md) · [Browse all Skills](https://github.com/Rave28/FSDP-Skills/blob/main/README.md#all-skills)

## Use and scope

Construct decision-ready integration of existing operational, business, administrative or research tables when row grain, keys, join cardinality, duplicates, missing values, identity ambiguity, units, revision time or conflicting source fields can change the result. Use for reconciliation, safe joins, deduplication with evidence, source-to-target mappings and metric-safe integrated datasets. Do not trigger for routine CSV summaries, spreadsheet styling, designing a scientific acquisition/labeling experiment, cross-document claim audits, or guessing private identities. Preserve raw source and unresolved alternatives; never silently discard rows or infer source truth. Also use for complete-record revisions, late observations, retractions and as-of operational projections when changes to record identities or evidence can affect downstream decisions. Include revision-bound enrichment when lookup or receipt identity is revision-specific.

Use the [Skill instructions](SKILL.md) for the task-specific procedure, applicability, expected deliverables and limitations.

## Example prompt

> Reconcile these sources, preserve exceptions, and verify the requested integrated output.

## Installation and evidence

Follow the [installation guide](https://github.com/Rave28/FSDP-Skills/blob/main/docs/INSTALL.md) for `data-quality-and-integration`. Use explicit selection for the first trial.

Source status describes repository admission. Consult the Skill and its references for assumptions, validation and result scope.

[Worked examples](examples) · [References](references) · [Scripts](scripts) · [Repository licensing](https://github.com/Rave28/FSDP-Skills/blob/main/docs/RELEASE.md#licensing-and-disclosure)

## Related Skills

- [csv data summarizer](https://github.com/Rave28/FSDP-Skills/blob/main/skills/csv-data-summarizer/README.md)
- [Recurring Workflow Design](https://github.com/Rave28/FSDP-Skills/blob/main/skills/recurring-workflow-design/README.md)
- [Source Driven Development](https://github.com/Rave28/FSDP-Skills/blob/main/skills/source-driven-development/README.md)
<!-- END GENERATED SKILL GUIDE -->
