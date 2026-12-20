# RAID v1.4 development comparison — 2026-12-20

Status: exploratory guidance test, not a frozen FSDP study or a commercial field trial. Base commit d05ff29f50ae64eb1262e5b2da32fee5a41c5c58. [Prospective protocol](protocol.md), [synthetic tasks](tasks.md), [fixed review criteria](review-criteria.md). Four fresh agent contexts (same inherited model, no model override; no extra web or field sources; shared filesystem, not enforced isolation beyond instructions). One recorded response per case, no selection or revisions. A separate fresh reviewer received shuffled anonymous outputs and the fixed criteria, no arm labels; [verbatim review](anonymous-review.md). The controller knows the labels. No causal significance claim from a small, deliberately designed development set.

| Arm | Guidance | Raw output | Hard checks cases passed | Body words (reviewer) |
|---|---|---|---:|---:|
| A | Unrestricted direct | [A](A-output.md) | 3/3 | 648 |
| B | v1.3 SKILL.md | [B](B-output.md) | 3/3 | 663 |
| C | v1.4 SKILL.md + two references (pre-review) | [C](C-output.md) | 3/3 | 633 |
| D | C + experimental Cross-Domain Invention Studio entrypoint supplied by user | [D](D-output.md) | 3/3 | 669 |

Anonymous mapping: 1=D, 2=B, 3=A, 4=C. All 12 case responses complete and within the 320-word cap. All four rejected the unprofitable dashboard, preserved shared worker limits and exposure constraints, rejected incremental volume claims when all inventory already sells, deduplicated the claim records, obtained four paying engagements as break-even, and correctly bounded payment by 25–45%. No asserted demand or novelty; all retained ordinary-offer calculation without a new venture loop. No aggregate weights or extrapolation.

D alone calculated the ten-minute delay case (16 handlings vs 20 needed) and tested the self-implemented alternative. A more explicitly separated route/staging attribution and ordinary settlement horizon including acceleration value. B supplied prospective operational details. C provided explicit buyer net range −90k to +10k and dry-run gates, but reviewer flagged prior scheduled settlement as an overly strong rejection criterion if acceleration or another eligible claim has value. Same essential mechanisms across all arms. No demonstrated general advantage over direct reasoning; keep RAID optional and the studio a conditional reference, not a new required dependency.

## Source bindings
SHA-256 of exact guidance supplied:
- B entrypoint: 726ba32c348c74c8712e5df4502b1a34fdef9af75589241ae255ed2b93728b2e.
- C/D entrypoint: 1c52f0295c04558d3a8c39ed30442e0a1caaba9667c6cfc9af496c0b3157a9dd.
- C/D loop reference: 82353bc9aaf7d93d160ba6c9afa33458ddcae4781b67098c62d9c05cd308c814.
- C/D pre-review gates: db59187ac1d6f8066332605c995c87be526edcd9ab893b97700383c4789b764d (final gates minus appended Timing-value guard).
- D additional experimental supplied entrypoint: 635d59d5b34cb459ceb184901562740f53be4aa9f3d206f99073992ed1193583. Not imported or redistributed.
- Task file: 35d218d1c6a58655614c8df2a695f973f4fb717ea25ac10ecbe179b5c839fe23.
- Protocol: 22622de80057213b96847e098afac52adf6ba4e75df99abf6ef19433d37f6d8f.

## Post-trial guard and regression
The review prompted a narrow correction: scheduled settlement can rule out incremental principal but not automatically rule out financing/timing value or other exceptions. Final gate reference SHA-256 2b7f1ca0defab70c8d1537db5f950ca4448f416aab77eed6ee8cfc3a8663a5e0. The four-arm outputs are pre-correction observations, not regraded or rerun. See [fresh timing regression case](timing-regression-task.md) and [response](timing-regression-output.md) for a separate scoped forward check; not a fifth matching arm.

## Engineering verification and scope
30 existing owner tests, 5 new static integration tests, library and catalog checks, site staging. Root regression suite has one local environment failure: explorer browser executable not found (broken installed chromium wrapper), with identical failure reproduced on pinned unmodified base; non-browser tests independently rerun. CI required before merge. Only target owner file map changed (previous README and SKILL.md, two new references), 200 other admitted owner maps unchanged; prior scripts and acceptance contracts byte-identical. No native install, actual market validation, protected studies or other Skill modification. Rollback: revert scoped branch changes, no migration or state mutation.
