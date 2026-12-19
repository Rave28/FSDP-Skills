---
name: temporal-attribution-auditor
description: 'Plain language: check whether an earlier event, publication, or approval could really have caused or enabled a later result. Examine consequential event-order claims when a purported intervention, publication, approval, observation or measurement is said to have enabled or caused a later result. Build a source-linked typed timeline, distinguish event, observation, effective, publication, revision and report times, and identify impossible or unresolved attributions. Use for cross-domain temporal attribution or as-of information availability disputes, not a routine date lookup, general chronology summary, specialized REFLEX vintage admission, a full causal-effect experiment or generic conflicting project status. Also use for jointly constrained timestamp windows or exact revision/recipient availability when pairwise order checks may be misleading.'
---

# Temporal Attribution Auditor

## Distinct purpose

Determine whether the **required temporal ordering** for an attribution or information-availability claim is supported. A necessary ordering can invalidate an attribution when violated; matching chronology alone cannot prove causality. Keep chronology separate from mechanism, effectiveness and scientific validity.

## Input

Use the exact consequential claim, the alleged intervention or information source, the target outcome/decision, accessible original records and source versions, timestamps with timezone/granularity/uncertainty, and any relevant project source-admission law. Never convert a document's upload date into the date of the underlying observation without evidence.

## Procedure

1. **Bind the claim and necessary order.** State why event A must precede B (causal intervention, available decision evidence, authorization, treatment exposure). A different time-order target may have different necessary conditions.
2. **Type every time.** Distinguish physical event, data collection, model inference, intervention, publication, effective date, first available version, revision, decision and retrospective report. Preserve unknown timezones and interval uncertainty.
3. **Link each time to evidence.** Record locator/version, actual inspected source versus summary/report, and uncertainty interval. Do not invent a minute-resolution clock from a date-only reference.
4. **Assess order, including partial order.** Classify `ORDER_SUPPORTED`, `ORDER_CONTRADICTED`, `ORDER_AMBIGUOUS` or `TIME_UNAVAILABLE` with a statement of what must be true. A post-outcome intervention cannot explain an earlier completed outcome; overlapping timestamp intervals may not resolve direction.
5. **Bound the inference.** If chronology contradicts a necessary condition, narrow/refute that *specific attribution*. If chronology is consistent, report that the temporal condition is met **but causation/effectiveness remains unestablished**. For after-the-fact data revisions, do not treat them as historically available before observed publication.
6. **Hand off to specialist only if needed.** `fsdp-skill-evaluation` owns method-effect comparisons; `reflex-vintage-provenance-guard` owns REFLEX historical data contracts; `operational-state-reconciler` owns conflicting work states; `evidence-claim-lineage` owns full source-backed substantive claim tracing.

## Optional exact temporal projection (v1.1)

When several necessary order/lag conditions must hold in one history, do not infer joint feasibility from pairwise possibilities. Read [joint temporal feasibility](references/joint-temporal-feasibility.md) and use `scripts/temporal_projection.py` on a finite analyst-admitted record. Preserve relative timing from shared clocks even when absolute intervals overlap. Separate inconsistent baseline facts, individually impossible order, jointly impossible order, ambiguity and unavailable time. For an as-of claim, bind the exact information revision and consumer to an availability event and the decision; do not substitute publication or effective dates. Return feasible schedules as mathematical witnesses only. Keep alternative explanations in separate records, and preserve direct reasoning for simple timelines. The checker does not authenticate records, prove causal effects, or override domain admission rules.

## Output contract

Return `target_claim`, `necessary_event_order`, `event_type`, `time_or_interval`, `source_and_version`, `original_opened`, `order_verdict`, `permitted_claim`, `remaining_causal_or_source_gap`, and one discriminator when consequential. Use [event-time example](references/attribution-timeline.md) for ambiguous timestamp windows.

## Failure boundary

A later model prompt cannot explain a mathematical result already obtained earlier. This corrects attribution without erasing the earlier useful result. On the other hand, two interventions happening before an outcome are not enough to decide which caused it. No implied monitoring, provenance admission or retrospective certification.
