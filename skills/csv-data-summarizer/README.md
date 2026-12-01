# CSV Data Summarizer — v2.3 local candidate

Adaptation of the mounted v2.1.0 CSV Data Summarizer originally attributed in its README to https://github.com/coffeefuelbump/csv-data-summarizer-claude-skill. The original local source and documentation are retained separately in the cycle's baseline archive. The original README described the project as MIT; a license file was not present in the inspected local skill folder. No upstream redistribution/license conclusion is asserted; this is a local development candidate for the user's library.

`python analyze.py resources/sample.csv` prints a lexical profile. `--schema FILE --json` returns declared-semantic statistics. `--chart COLUMN --outdir NEW_DIR` creates an explicitly requested plot for a declared numeric or category field. Read `references/lexical-and-grain-contract.md`. No automatic full analysis or chart generation on mere attachment. No installation or host activation is implied.

Optional per-measure `unit_column` enforces the declared literal unit label for every observed value before aggregation; it does not convert units or authenticate measurements.
