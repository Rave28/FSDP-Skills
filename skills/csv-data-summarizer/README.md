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
