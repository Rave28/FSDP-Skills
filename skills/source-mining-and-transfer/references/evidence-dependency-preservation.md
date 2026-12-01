# Evidence dependency preservation (W034)

Both global and scoped-edge replacement preserve their distinct semantics. Report structural diagnostics over the effective target closure, including newly reached providers, even when a cycle blocks proof use. Existing primary statuses remain unchanged; the additional issues are review signals.

- coalesced_edges: repeated exact consumer/provider/property relation after rewrite.
- provider_merges: different original providers merged into one provider at one consumer, including different required properties.
- shared_providers: the same provider serves distinct consumer/property pairs, including cross-consumer sharing and already present shared dependencies; retain the original providers.
- shared_evidence_units: distinct reached node IDs declare the same non-null evidence-generating unit.
- shared_source_revisions: same source ID and revision across distinct nodes, not automatically the same experiment; one paper can contain independent experiments or dependent analyses.
- unknown_evidence_nodes: missing unit or unknown/hypothesis access. Unknown is not evidence of independence.
- independence: NOT_ESTABLISHED. Neither absence of these diagnostics nor matching results certifies independence. Actual independence may require data lineage, shared premises, causal structure, sample overlap or independent checking. Use Shared Assumption Challenger for that consequential claim.

Examples: A and B provide p and q to T; replace both with C providing p,q. No repeated edge is required for provider merging. If X consumes p and Y consumes q, the common provider may still matter to their joint consumer. A and B can retain different provider IDs but declare the same experiment, so preserve evidence-unit overlap. If units differ but source revision is the same, investigate only if independence matters. Distinguish detected sharing from proof invalidity: a shared lemma may be entirely legitimate. Keep original graphs, assumptions, exact operation and input digest. This helper does not prove theorems, identify hidden provenance, or infer independence from absence.
