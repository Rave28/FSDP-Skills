# CSV Data Summarizer

This Skill preserves the FSDP lexical profiler, exact declared numeric summaries,
row-unit checks and optional charts. The historical local adaptation was
inspired by [CSV Data Summarizer v2.1.0](https://github.com/coffeefuelbump/csv-data-summarizer-claude-skill/tree/9b3affd270f85aaf1c8a7a457f510034d5736cde).
This tree uses the FSDP implementation and a synthetic sample in place of the
upstream data and requirements. See the [repository release notes](../../docs/RELEASE.md#licensing-and-disclosure) for the historical licensing boundary.

From this Skill directory, compare the lexical profile with the declared-schema profile.

```sh
python analyze.py resources/sample.csv
python analyze.py resources/sample.csv --schema examples/sample-schema.json --json
```

`--chart COLUMN --outdir NEW_DIR` creates an explicitly requested plot and
requires matplotlib. See the [lexical and grain contract](references/lexical-and-grain-contract.md)
for missingness, exact arithmetic and declared-unit behavior.

<!-- BEGIN GENERATED SKILL GUIDE -->
**Professional applications** · 2.3 · Reconciled source

[Read the Skill instructions](SKILL.md) · [Browse all Skills](https://github.com/Rave28/FSDP-Skills/blob/main/README.md#all-skills)

## Use and scope

Plain language: summarize a CSV file with basic statistics, categories, missing values, data quality checks, and simple charts answering my question. Profile, summarize, or visualize CSV data for a requested analysis. Use for CSV structure, descriptive statistics, data quality, categories, numeric measures, and quick charts when they answer the user's question. Preserve identifiers, missing-value semantics, units, row grain, and source versions. Do not trigger solely because a CSV is mentioned or attached when the task is unrelated; for a focused lookup or conversion do only that task. For consequential metric definitions, joins, or governed datasets use the corresponding data-quality or analysis owner when needed.

Use the [Skill instructions](SKILL.md) for the task-specific procedure, applicability, expected deliverables and limitations.

## Installation and evidence

Follow the [installation guide](https://github.com/Rave28/FSDP-Skills/blob/main/docs/INSTALL.md) for `csv-data-summarizer`. Use explicit selection for the first trial.

Source status describes repository admission. Consult the Skill and its references for assumptions, validation and result scope.

[Worked examples](examples) · [References](references) · [Supporting resources](resources) · [Repository licensing](https://github.com/Rave28/FSDP-Skills/blob/main/docs/RELEASE.md#licensing-and-disclosure)

## Related Skills

- [Data Quality and Integration](https://github.com/Rave28/FSDP-Skills/blob/main/skills/data-quality-and-integration/README.md)
- [Multi-Format Deliverable Production](https://github.com/Rave28/FSDP-Skills/blob/main/skills/multi-format-deliverable-production/README.md)
- [Normative & Institutional Reasoning](https://github.com/Rave28/FSDP-Skills/blob/main/skills/normative-institutional-reasoning/README.md)
<!-- END GENERATED SKILL GUIDE -->
