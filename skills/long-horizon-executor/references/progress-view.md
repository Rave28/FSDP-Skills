# Evidence-aware progress views

## Purpose and trigger

Give the user a compact orientation view when the roadmap is meaningful: long multi-step work, a material milestone or blocker change, a resumed task, a handoff, or an explicit progress request. The display is optional, proportionate and derived from the existing authoritative project roadmap or reconciled checkpoint. It never owns state or changes an approval. A short direct answer needs no progress chart. An exploratory research tree can remain open-ended rather than become a fixed checklist.

## Produce the display

- Use stable IDs and short human-readable titles. Keep earlier completed work in scope; do not confuse historical completion with a claim independently rechecked in the present turn. When relevant show the record's last checked time or revision and scope. A stale or inaccessible claim needs a visible qualification, not a green check solely because a summary says done.
- Show one current/next step only if it is actually supported and lawful; several independently ready branches may coexist. Put a short specific blocker or evidence gap beside affected items. Distinguish `VERIFIED_DONE` (checked acceptance in its recorded scope), `IN_PROGRESS`, `PENDING`, `BLOCKED`, `PROVISIONAL`, and `CANCELLED`. A proposed study is not started; an unavailable experiment is not a failed result. A historical valid result remains history when a later premise changes. Do not show it as currently applicable without the required check. A revoked permission blocks new actions; it does not by itself erase valid earlier evidence.
- Use native simple visual status marks or a plain Markdown fallback. Preserve labels, not color alone: ✓ checked within scope; ◉ active; → supported next; ○ planned; ⏸ blocked; ◐ provisional/recheck; – cancelled. Prefer one compact column and short secondary explanations; avoid decorative dashboards, wide tables and repeated status narration. Collapse old completed sections only when useful; retain a way to recover their exact evidence. Do not hide material blockers or alternatives. Do not use icons to imply precision absent from records.
- If a fixed set of milestones exists, an optional count of recorded verified/non-cancelled milestones is legitimate. It is not percentage completion of science, time, effort, quality or outcome. For changing scope, show the revision and changed denominator, or omit the count. No invented weights, time forecasts or progress scores. For an open research frontier prefer achieved findings and open branches instead of percentages.
- A view can be updated after a meaningful state change without rescanning the archive. Reconcile only affected evidence, current inputs and dependents when their dependency inventory is adequate. If it is incomplete, widen the review or label uncertainty. Never assume an unseen change did not occur. No background monitoring.
- Do not write new persistent records merely to render the view. Keep checkpoint history, evidence and current decision authority separate. Do not make copies of the roadmap authoritative in multiple skills. Link the exact current state when accessible; a handoff can carry a compact projection with its source locator and omissions.

## Optional read-only renderer

For an existing **reconciled** v1 checkpoint only, run:

`python scripts/render_progress.py path/to/checkpoint.json --locale ar --next-id T2`

English is the default; omit `--next-id` if no supported next item is identified. The explicit ID is supplied by the responsible decision owner after checking actual permission, constraints and readiness. The script checks structural readiness only, not authorization, source currency, actual evidence or file availability. It calls the v1 structural validator through the shared raw JSON loader, shows the recorded evidence classes, timestamp if supplied and exact next action, and refuses inconsistent inputs. It does not resolve stale status automatically, choose a next action, mutate data, fetch evidence, or implement AND/OR reasoning. Use prose with qualifications when the existing ledger cannot represent the situation. Test via `python -B -m unittest test_render_progress.py` from `scripts/`.

## Illustrative view (not an observed run)

**Roadmap — recorded checkpoint r7**

✓ 001 — Recover source (checked at r7)

→ 002 — Analyze current revision (next authorized local check)

⏸ 003 — Field validation (missing reference data)

○ 004 — Final report (depends on analysis)

If r8 changes the source, do not continue displaying 002 as verified merely because r7 completed it; retain r7 as history and recheck its dependents. If a field test is optional, do not let it block unrelated theory.
