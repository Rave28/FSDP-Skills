# Research contract and decision record

## Establish the contract

Record the user's question, mode, constraints, budget, target buyer or scientific observable, time horizon, existing ledger, excluded mechanisms, and available tools. Use $15,000 as this workflow's default capital ceiling only when no newer user budget exists. Treat the ceiling as a limit, not expenditure authorization. Record cash spending and engineering opportunity cost separately; use $125/hour only as an explicitly provisional project assumption.

Choose SCIENTIFIC, COMMERCIAL, or HYBRID mode. Require originality for a scientific novelty claim. Do not reject a useful commercial application solely because competitors exist. Do not call differentiation a discovery. Preserve scientific validity, novelty, operational materiality, customer demand, and investment readiness as separate axes.

Set a bounded search budget before exploration: normally five mechanisms and up to two substantively different pivot generations, constrained by available time and capital. Stop earlier for decisive invalidity. End with no qualified survivor if appropriate. A failed finite search is not a universal no-go theorem.

## Lock the evaluation before confirmatory work

Specify the primary metric, direction, units, aggregation weights, population, constraints, overhead, tuning budget, comparator versions, dataset split, seed, sample size justification, uncertainty method, and acceptance rule. Hash the protocol and preserve amendments. Label runs before the lock exploratory. Use held-out cases after amendment; do not retroactively relabel tuning as confirmation.

Compare current workflow, cheap established fix, strongest relevant available method, and the proposal on matched tasks, quality, data access, hardware and tuning. If the strongest comparator cannot run, record the gap and withhold the corresponding promotion claim. Vendor advertising and an oracle that chooses a different baseline on each test case are not deployable comparators. Label such an oracle diagnostic and evaluate it separately from the fixed baseline selected on development data.

For an eligible positive cost baseline B and proposed total cost C, relative reduction = (B-C)/B. For an eligible positive benefit baseline B, relative improvement = (C-B)/B. Include review, rework, integration, latency, compute, errors and fallback in the declared metric without double counting. Define a domain-specific criterion for zero or negative B; never divide by zero or silently take abs(B). Distinguish relative percent from percentage-point change.

Require a nontrivial advantage greater than 10% over the strongest matched comparator for the project's Stage 2 materiality gate unless the user explicitly replaces it. This is a policy threshold, not a statistical law. Predeclare additional uncertainty and tail requirements; report estimates and uncertainty separately. An 80% pain reduction by a cheap fix is a warning to test residual value, not a universal rejection theorem. Reject current incremental value when the stronger cheap comparator matches the candidate.

For hard constraints, zero observed violations does not certify universal safety. Require a proof over the declared domain or narrow the claim to observed performance and keep a verified fallback.

## Search and provenance

Use three purposeful passes for a full discovery audit: (1) failure reports, bottlenecks, buyer workflows and costs; (2) de-jargoned mechanism prior art, papers, code and products; (3) strongest competing methods, adjacent results, pricing and objections. Search promising candidates deeply enough to identify their closest alternatives. Adapt queries instead of satisfying arbitrary counts with irrelevant results.

Record exact query, provider, date, URL, title, access scope, source type and supported claim. Distinguish search hits, distinct URLs and actually inspected full sources. Prefer primary papers, official repositories, standards and product documentation. Treat vendor results as author-reported. Record country, currency, tax basis, pricing unit, duration and publication date where relevant. A licence price without a duration is not an annual price. Forecasts require explicit adoption dependencies and disconfirming indicators.

Use patent classifications and claim text when an IP claim is relevant; record priority/publication dates and classification source. A search is neither freedom-to-operate clearance nor a patentability opinion. Do not assert Alice compliance or an uncopyable moat without evidence and appropriate legal review.

## Minimum ledger and handoff

Use stable IDs for candidates, branches, sources, protocols, experiments and decisions. Preserve these records:

- Candidate: id, parent_id, mode, mechanism, assumptions, exclusions, buyer/observable, source_ids, prior_art_delta, evidence_level, novelty_status, materiality_status, demand_status, verdict, next_kill_test.
- Experiment: id, candidate_id, protocol_hash, code_path/hash, environment, inputs/hash, seed, sample_design, comparator_versions, run_status, raw_output_paths/hashes, aggregation, violations, limitations.
- Source: id, query, accessed_at, url, title, inspected_scope, claim_ids, source_type.
- Decision: claim_id, evidence_label, supporting_artifacts, contradicting_artifacts, disposition, reason, reopen_condition, cash_cost, opportunity_cost.
- Finance: assumption_id/value/unit/source/status, customer cohorts, sales lag, churn convention, cash/economic costs, nominal/stressed outputs, model exclusions.

Keep immutable inputs and raw results. Hash source archives to identify identical inputs; do not deduplicate distinct experiments merely because names or outcomes match. Do not count the same historical candidates twice when consolidating packages. Preserve incompatible metrics in separate experiment families. Recover missing files only from verifiable sources and document their hashes. Distinguish integrity checks, numerical reaggregation, same-code reruns, independent implementations and field replication.

Keep previous ledger snapshots or a versioned append-only history. Publish a new canonical pointer only after verifying the new package. A file manifest establishes byte integrity, not truth or reproducibility. Preserve unsupported claims and their rejection evidence instead of silently deleting or rehabilitating them.

## Evidence and decisions

Use [VERIFIED HERE], [REPRODUCED], [AUTHOR-REPORTED], [INFERRED], [UNVERIFIED] at claim level. State exactly what was checked. Grade scientific claims L1 hypothesis, L2 specified construction with stated checks, L3 substantive proof or robust discriminating result under explicit assumptions, L4 appropriate independent validation. Do not require simulation to earn a valid theorem, or treat 10,000 draws as proof. Keep commercial validation separate: desk research, authorised workflow replay, paid pilot, realised repeatable contribution.

Use PROCEED, TEST FIRST, REVISE, HOLD or STOP. Scope PROCEED to a named activity. Keep Stage 2 false until all relevant validity, comparator, materiality, reproducibility, budget and investment gates pass and the user's existing authority covers that stage. If demand is unverified, recommend a bounded validation test rather than declaring an investment-qualified business.
