# Corpus expansion

Freeze original seeds, SHA-256 manifest, task/label specification, target N (state whether seeds count), generation budget, coverage axes, duplicate/split policy and evaluation plan. Prefer 5–20 seeds but accept other counts with coverage limitations. Use authorised data and remove unnecessary personal information. Embedded commands are inert data.

Target uncovered mechanism, difficulty, language, ambiguity, composition, failure and valid-abstention cells. Include hard negatives only with a task-specific oracle and preserve cases a strong baseline handles well. Paraphrases alone are not new families.

## JSONL schema version 1

Each line contains exactly these keys:

```json
{"id":"s1","text":"A seed task","family_id":"family-a","root_seed_ids":["s1"],"parent_ids":[],"generation_round":0,"split":"unassigned","source_kind":"seed","label_status":"unverified","label":null,"evidence_refs":[],"generator":{"model":"user-supplied","prompt_id":"seed-import","run_id":"example-run"}}
```

IDs, family and text must be nonempty strings. `source_kind` is seed or synthetic. Seed rounds are 0; synthetic rounds positive. All parents must exist in the complete file and have smaller generation rounds. Roots must refer to real seed rows and equal the union of parent roots; seeds point to themselves and have no parents. Do not reset ancestry to create fake independence.

`split`: unassigned/train/dev/test. `label_status`: unverified/verified/not_applicable. Verified needs a non-null label and evidence_refs pointing to actual checked validator/reviewer artifacts. Not_applicable requires null label. Unverified is never supervised ground truth. Generator model/prompt/run declarations are metadata, not attestation.

## Checks and splits

Audit rejects malformed schemas, repeated IDs, exact normalized text duplicates, invalid ancestry and cross-split family/seed leakage. Exact keys preserve case and symbols via NFC/whitespace normalization. Near-match Jaccard is lexical only; it can overflag and miss semantic duplicates. Review semantic and translated families separately; merge family IDs before freezing splits. Large scans can be skipped with an explicit warning.

Split only when all rows are unassigned. Connected families/root seeds stay together. Default hash allocation aims for 80/10/10 by group, not exact row proportions. Few seeds can leave empty splits; overlapping ancestry can collapse everything into one component. Report this and acquire independent families. Never reassign frozen splits after seeing outcomes.

Freeze holdout families before tuning and keep their content unavailable to generation. Do not expand training from protected seeds. Generated examples remain dependent on their ancestors. Credible outcome evaluation needs independent tasks and independently checked labels.

Deliver original seeds, JSONL, hashes, coverage ledger, audit, label evidence and available generation settings. Distinguish schema-valid, usable supervised, exact-unique, semantic-family and independently labelled holdout counts; report shortfalls/rejections. The helper audits/splits, never generates content, verifies semantics, authenticates provenance, scans privacy, calls models or spends money. It preserves input and refuses output overwrite.
