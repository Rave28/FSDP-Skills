# Scientific sources and source-mining record

Selective source study on 26 November 2026. Public bibliographic abstracts and relevant specification sections were inspected; no systematic review, complete-paper audit, source-application execution or novelty certification. The package contains locally authored instructions and code, not copied third-party implementation or prompts.

| Source | Transfer into this Skill | Limit |
|---|---|---|
| Baltrusaitis, Ahuja, Morency, *Multimodal Machine Learning: A Survey and Taxonomy*, TPAMI 2019, [DOI](https://doi.org/10.1109/TPAMI.2018.2798607), [abstract](https://pubmed.ncbi.nlm.nih.gov/29994351/) | Alignment and fusion are distinct challenges, motivating the observation-to-world relation. | Survey taxonomy is not a guarantee of reconstruction correctness. |
| Dechter, Meiri, Pearl, *Temporal Constraint Networks*, AI 1991, [DOI](https://doi.org/10.1016/0004-3702(91)90006-6) | Real time-point differences, disjunctive temporal intervals, compatible scenarios. | The exact helper is an independently written bounded difference-constraint enumeration, not a new general TCSP algorithm. |
| Furgale, Rehder, Siegwart, *Unified temporal and spatial calibration for multi-sensor systems*, IROS 2013, [DOI](https://doi.org/10.1109/IROS.2013.6696514), [ETH record](https://www.research-collection.ethz.ch/items/487b06bb-dcbe-411d-ab46-8580147273ac) | Joint time and spatial registration motivates shared calibration and same-branch association. | Their continuous-time maximum likelihood calibration and experimental validation are not implemented or reproduced here. |
| [RFC 5905](https://www.rfc-editor.org/info/rfc5905/), NTPv4 | Distinguish offset, delay, dispersion, jitter, arrival time and clock evolution. | Actual synchronization accuracy needs device evidence; do not take an arbitrary protocol statistic as a guaranteed bound. |
| W3C [PROV-DM](https://www.w3.org/TR/prov-dm/) | Preserve source entities and derivation/activities behind interpreted evidence. | A provenance relation does not prove truth or statistical independence. |
| W3C [Media Fragments URI 1.0](https://www.w3.org/TR/media-frags/) | Temporal, spatial and track anchors with defined coordinate/interval conventions. | A fragment address is not inspection or proof of content. Half-open media locator semantics are not silently replaced by closed solver constraints. |

## Awesome AI Apps implementation anchors

Repository `Arindam200/awesome-ai-apps` at pinned commit `147939c6022029d2ea3caf425f46539df034e372`. Source connector returned the file bodies; selected implementation excerpts inspected (not live runs). Use `https://github.com/Arindam200/awesome-ai-apps/blob/147939c6022029d2ea3caf425f46539df034e372/` followed by path.

| File and blob | Source observation | Adaptation |
|---|---|---|
| `rag_apps/video_rag/ingest.py`, `487f3c6141e5dcbb70315fe21a1e899ea99d2b7e` | `split_clips`, `ingest_video` retain start/end and clip path, embed clips. | Retain actual media segment anchors and distinguish original vs transformed coordinates. |
| `rag_apps/video_rag/rag.py`, `4e7f4f168755881d90ee63eba4daa02c174fef04` | `retrieve` returns timestamp and similarity; `answer` builds context from timestamp, start/end and score rather than decoded clip content in the inspected path (lines 46-62). | Retrieval is not inspection; require original relevant evidence or restrict the claim. Not a measured failure rate. |
| `rag_apps/liteparse_invoice_auditor/app.py`, `56840010bf1f258f36deba2bcc4cfba85f4877c8` | `parse_document` retains text boxes/page dimensions; `find_evidence_boxes` uses normalized substring matches; `render_evidence` selects a page with fallback to first page and highlights possible matches (137-215). `audit_document` truncates the joined markdown at 60000 characters (249-256). | Preserve exact page/region/version and ambiguity; no fabricated page match or full-coverage claim from a locator. |
| `advance_ai_agents/financial_document_os/backend/app/intelligence/normalize.py`, `a23d962beb0105ce75ac606a58b0d9c0c3ee8eea` | `_unwrap`, `normalize_extractions` retain raw extracted fields and bounding-box citations; entity confidence uses min(scores) (24-31, 165-209). | Keep primitive lineage and interpret extraction score separately from calibrated physical uncertainty. |

The synthetic clock/space examples, proof of interval union/discrimination and exact helper are locally constructed applications of established mathematics. Their purpose is a reusable scientific operation; neither priority nor causal model improvement has been established.
