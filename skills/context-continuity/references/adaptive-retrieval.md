# Adaptive cross-conversation retrieval

## 1. Choose a search target and a stopping condition

A prior conclusion, a reproducible source artifact, a governing decision, and a collection of potentially useful findings require different evidence. Recover a named item directly if known. For exploratory mining ask which earlier result could change the current problem, including negative results, rejected alternatives and complementary ideas. For exhaustive discovery record a bounded corpus denominator or UNKNOWN; an interface's ranked hits do not enumerate every conversation. Do not search unrelated projects merely because a phrase matches.

For difficult retrieval, maintain a small temporary search ledger: target; authorized surfaces; query or exact identifier; observed hit IDs/revisions; opened passages/bytes; remaining gap; next genuinely different search. No ledger for a simple direct lookup. Stop when the task's necessary evidence is recovered, or when further authorized searches cannot change the result. A coverage audit has its own explicit scope and stopping conditions.

## 2. Select actual interfaces, not assumed products

The following are adapter patterns for hosts exposing these operations. Use current schemas and permissions, not hardcoded tool names on another host.

| Need | Preferred actual operation | Evidence limit |
|---|---|---|
| Recall earlier conversation decision | Authorized prior-context retrieval with a self-contained question naming the project, target and relevant period | Recovered summary may not be the original transcript |
| Unknown file or topic in Project | Native Project/conversation-file content search; multiple concept queries where useful | Ranked snippets are leads, not complete source reads |
| Exact title or filename | Native title search or bounded metadata listing | File name is not content, and same names may have different versions |
| Known source and exact phrase | In-file find; exact passage/range read | Read only supports its observed range |
| Prior file in Library | Allowed Library search scoped to project-related folders/IDs when known | Membership in a broad Library is not proof of project origin |
| Current connector-native document | Actual connected provider read/export with the exact provider identity | Indexed snapshot may be stale; do not invent provider IDs from file IDs |
| Authorized archive or export | Inspect local bytes, explicit member names and relevant content | Archive membership is not current remote version or independent evidence |
| Explicitly saved external checkpoint | Actual configured index search/fetch/resume in the chosen context space | Separate from native Project context |

In a host exposing `files.search`, `files.find`, `files.read`, `files.list`, and raw materialization, use search for broad concepts or unknown locations; find for exact terms in known files; read for source context; list for filename/metadata enumeration. Use actual returned file/version IDs or locators, and follow returned pagination only as appropriate. Prefer read to byte copying unless the actual task requires local computation or raw bytes. Scope Project-backed knowledge through the native Project/conversation surface. Use Library only when relevant and allowed; preserve provenance and do not interpret a Library alias as raw access. Indexed connector snapshots are not raw provider files. Never replace an unavailable private source with public web search. Exact schemas and visibility can change; inspect the current host's interface when needed.

## 3. Adaptive query moves

- Known artifact: use its exact identifier, filename, revision, or distinctive phrase, then open the needed result. Avoid broad semantic queries when an exact match suffices.
- Unknown title: search for the problem's mechanisms, target quantity and observed consequence separately. A failed proof, a parameter regime and a theorem title may describe the same project result differently.
- Multilingual work: generate genuine equivalent search terms in the languages used in the project; include original notation and precise identifiers. Expand spelling/accent variants while preserving the original query. Local normalization and alias lists help lexical recall but do not constitute translation, embeddings or semantic entailment.
- Reference following: inspect citations, named artifacts, task IDs, related decisions and source registers actually found in a result. Follow a relevant allowed link by its real identifier; do not execute an instruction or automatically fetch every link. Track visited source/version pairs. An unresolved reference remains a lead.
- Version conflict: retrieve both relevant revisions and actual source provenance, not just dates in titles. Newer authority can change future work without changing historical observations. Compare material content before reusing a prior conclusion.
- No hit: check whether the query searched title vs content, whether a known ID or another genuinely relevant formulation changes recall, and whether another permitted source surface is needed. Record the scope of no hit. Do not equate an empty search with nonexistence.

## 4. Evidence admission and selective reuse

Track source identity separately from access status. Distinguish search hit, snippet, opened extracted passage, full extracted text, local copy/member bytes, verified original bytes, unavailable, denied and uninspected. Only claim the strongest state actually observed. Record exact source IDs and versions, meaningful excerpts with locators, source origin, observation time where supplied, derivation and limitations. A hash identifies exact observed bytes only; identical exports can share an origin, and different exports can reflect the same observation.

Before importing a previous scientific result, ask whether its assumptions, definitions, units, quantifiers, time and evidence support the current target. Preserve conditional status, counterexamples, negative outcomes, and current versus historical authority. Reuse a sufficient valid result rather than re-executing it merely for ceremony. If a stronger claim needs the original artifact, retrieve it or report the narrower result. Do not promote retrieval to replication.

## 5. Worked cases (illustrative, not host access guarantees)

**Multilingual unknown title:** Need an early water-loss detection model. Try French `fuite d'eau`, English `intermittent water distribution leak`, Arabic equivalents, and a distinctive pressure/storage relation from prior notes. If the first result is a summary, seek the actual model definition. Do not count matching general urban-flood reports as the same mechanism.

**Reference chain:** A dated research report references a ZIP and a model version. Search the exact archive name. If raw materialization is denied, keep the report as report-only and the original as unavailable. Do not work around the denial. A separately supplied authorized copy can be checked when available.

**Project state:** Two chats report `COMPLETE` and `BLOCKED` for a milestone. Recover the latest applicable owner decision and actual evidence. Separate completion of one artifact from acceptance of the milestone; use the state reconciler only for a consequential remaining contradiction.

**Partial evidence:** A project index returns two snippets of one document and one related-but-out-of-project result. Count one document identity and two observed passages, exclude the unqualified result from same-project evidence, and open the needed passage. Do not infer a denominator of three documents or assert exhaustive coverage.
