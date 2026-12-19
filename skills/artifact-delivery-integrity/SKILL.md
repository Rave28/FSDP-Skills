---
name: artifact-delivery-integrity
description: 'Plain language: verify final delivered files, ZIP contents, formats, versions and download links match exactly what was promised to the recipient. Verify an actual multi-file, multi-format, versioned or packaged deliverable, or investigate a disputed final file/link, after artifact creation. Check exact current-session files, promised formats, ZIP members, revisions and download references; return a physical delivery manifest. Do not trigger for text-only answers or routine creation of one file already checked by its PDF, DOCX, spreadsheet, slide or other authoring workflow. Include revision-bound source/export and post-render QA checks across related local deliverables.'
---

# Artifact Delivery Integrity v1.1 (revision-bound delivery candidate)

## Scope gate

Activate for a multi-artifact handoff, versioned package, explicit delivery audit, or a reported missing/stale link. For a single ordinary PDF, DOCX, slide deck or workbook, the authoring Skill remains responsible for creation and its required rendering/inspection; avoid duplicative checklists. A final file created in an earlier chat is not assumed to exist in this container. Read [routing cases](references/trigger-cases.md) only when the activation boundary is disputed.

## Input contract

Accept the user's actual requested outputs and formats; the source versions and required components; the created file paths or artifact IDs; and any applicable format-specific QA rules. Distinguish an attachment listed in metadata from a locally readable file. Do not fabricate a download path from a filename.

## Operation

1. Convert the user's deliverables into a short output checklist: expected file, exact format, revision, required members or sections, and any accompanying download reference.
2. Verify each final file **after its last write** in the current environment: exact file exists, is nonempty when expected, is readable, and matches the promised format. Open/parse it where applicable. Record hash/size when identity matters.
3. Apply appropriate format QA: render and visually inspect paginated documents when the authoring workflow requires it; inspect spreadsheet data/formulas for a workbook; inspect slides visually; for ZIPs verify archive readability/CRC and member names, and compare required member hashes when a manifest is supplied. These checks complement, not replace, the specialist's rules.
4. Ensure links point to the exact verified artifact in the *current* session. A previous conversation's sandbox path, a Library title, or a stale temporary file is not a verified downloadable output.
5. If an output is missing, malformed, or unverified, repair within authorized scope and recheck; otherwise report the limitation and do not claim completion.

## Output contract

Provide the verified artifact links or paths and a compact delivery manifest: `requested_output`, `actual_path_or_ref`, `format`, `size/hash_if_checked`, `last_revision_checked`, `validation_performed`, `status`, `limitations`. Use `DELIVERED_VERIFIED`, `PRESENT_UNVERIFIED`, `FAILED_CHECK`, or `NOT_CREATED`, not a blanket PASS.

## Direct-answer nontrigger

For “Explain how ZIP files work,” answer directly. No artifact exists to verify.

## Failure case

A delivery message links to an old ZIP while a new report has been saved elsewhere. Reject the old link until its path and member contents match the requested final revision; successful tests on the original ZIP do not validate the revised ZIP.

## Authority and composition boundary

This skill checks the integrity of tangible outputs only; it does not write the report, decide scientific validity, sign off a release, certify acceptance criteria, or grant access to an external workspace. PDF/DOCX/slides/spreadsheet specialists own content creation and visual QA. `long-horizon-executor` owns task completion; `acceptance-evidence-trace` (candidate) owns whether a requested outcome was substantively met. Do not claim remote delivery without observing the remote action.

## Bind checks and exports to the exact revision (v1.1)

When an editable artifact, derivative export, embedded asset, preview or localized rendition is part of a coordinated delivery, identify the exact bytes used and the exact final checked bytes. Rechecking a link or final ZIP alone cannot establish that the PDF was produced from the intended DOCX or that an earlier screenshot matches a revised slide. Record real export/import action, parent revision, child file hash, format QA result and the hash of the file actually reviewed. If the parent changes or the reviewed version differs, mark the dependent artifact stale or require revalidation. A digest is an association, not authentication of a claimed operation. Native objects without local bytes require actual native version/receipt observations; never invent a file hash from a URL.

Read [revision-bound local delivery](references/revision-bound-delivery.md). `python -B scripts/delivery_manifest.py ROOT MANIFEST.json` checks actual local byte hashes, bounded shallow formats and declared parent/QA digest relations. It never performs layout or semantic review. Use only known local generated/trusted files; no extraction, no external calls, no proof of safe parsing of hostile artifacts. Continue independent checks when a required artifact is missing. Multi-Format Deliverable Production owns constructive dependency planning; Cross-Artifact Consistency Auditor owns shared semantic claims; format-specific authors own render/recalculation/playback checks. Do not force a manifest for a routine single-file output.
