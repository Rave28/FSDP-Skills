# FSDP Skills

Private, version-controlled development library for FSDP Cognitive Discovery.

## Mission

Develop useful, valid, original and transferable scientific, mathematical, engineering and professional reasoning operations. Direct reasoning is a valid success. Preserve independent useful capabilities, failure cases, corrected mechanisms and scientific value without financial ranking of pure research. A verified artifact or successful local test is not proof of model uplift.

## Start here

- `AGENTS.md`: rules for ChatGPT, Codex and other authorized development agents.
- `docs/WORKFLOW.md`: contribution, validation, release and rollback.
- `docs/ARCHITECTURE.md`: library structure and source authority.
- `docs/SECURITY.md`: scope and protected evidence exclusions.
- `docs/RECONCILIATION_ROADMAP.md`: dynamic source-bound reconciliation roadmap; 57 scheduled batches over the bounded 255-name baseline.
- `provenance/reconciliation/WORKFRONT.csv`: authoritative per-name workfront and evidence.
- `provenance/reconciliation/BATCH_SCHEDULE.json`: batch-specific purpose, priorities, modes and acceptance.
- `tasks/plan.md` and `tasks/todo.md`: exact next run card and readable baseline schedule.
- `docs/INITIAL_IMPORT.md`: historical seed and original bootstrap procedure (reference only).
- `catalog/library.json`: authoritative inventory for this checked-out revision. `BOOTSTRAP_EMPTY` means infrastructure only; `IMPORTED` identifies the admitted trees, not native installation.

```bash
python -B tools/library.py check
python -B -m unittest discover -s tests
python -B tools/library.py package context-continuity --out dist
```

The package command requires an admitted source tree and produces `dist/context-continuity/skill.zip`. See the import guide before using it on an empty bootstrap. The historical Skill Development Source Vault is retained separately. Never commit raw private conversations, account exports, credentials or held-out evaluation materials.
