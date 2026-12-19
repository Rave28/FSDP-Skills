---
name: adaptive-file-recovery
description: 'Plain language: find and recover a missing authorized file from broken links, archives or failed transfers, verifying the exact file contents. Recover missing authorized files by adaptive source discovery, exact identity checks, verified bytes and format-aware acceptance. Use for stale links, archives, Library gaps and failed transfers; never bypass access restrictions or claim original bytes from metadata.'
---

# Adaptive File Recovery — curated core

This edition selectively ports the general recovery method from the installed v1.7.0 candidate. Advanced provider scripts, evaluation logs and private operational cases are not included.

## Identify the target
Bind source/owner, name, revision, desired representation, known digest and size, authorized surfaces and purpose. A URL is only a locator. For a text-only goal, readable content can suffice; exact recovery requires actual bytes.

## Adaptive recovery
1. Try the strongest currently authorized native attachment, connector or official source.
2. Diagnose the observed failure: stale locator, missing inventory, expired URL, access denial, receipt without bytes, incomplete transfer, wrong revision or invalid structure.
3. Change route only where an independent authorized source or supported transfer operation can resolve that failure. Follow legitimate inventory cursors; never infer absence from a search miss.
4. Preserve access denials; no proxies, credential extraction, private-endpoint guessing, or alternative accounts to evade a restriction.
5. Bind a returned path to actual readable bytes. Check size, SHA-256 and required format/members. A locally computed hash does not independently authenticate the source.
6. Separate original, alternate edition, extracted text, archive snapshot and delivered file. Recheck the final artifact after any transformation.

Read [acceptance states](references/acceptance.md) and [route alternatives](references/route-playbook.md). Those references describe optional historical helpers that are not shipped in this curated port; do not invoke absent scripts.

## Boundaries
No external publication, storage or transfer authorization follows from this Skill. Do not execute untrusted recovered code. Context Continuity owns history recovery; Artifact Delivery Integrity owns final delivery verification. Return observed result, identity and integrity qualifications, and exact unresolved gap.
