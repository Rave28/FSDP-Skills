---
name: multi-objective-decision-lens
description: 'Plain language: compare options that trade off cost, quality, risk and other goals without hiding the tradeoffs behind one score. Analyze several feasible options when they advance different consequential objectives, trade off noncommensurable outcomes, or offer complementary secondary capabilities that one score or winner would hide. Produce an evidence-labeled objective matrix, scoped dominance analysis and conditional choices without inventing weights. Use for cross-domain portfolio or decision synthesis requiring explicit Pareto or complementarity treatment. Also use for comparing supplied business or operational policies across shared scenarios when cash-flow timing, service feasibility, uncertainty about demand or robust paired dominance changes the decision. Do not trigger for a one-number ranking, ordinary product research, brainstorming without a selection question, decisions with established project authority, or scientific method-benefit attribution.'
---

# Multi-Objective Decision Lens v1.2-local (decision-relevant completeness)

## Distinct function

Explain *which options remain defensible under multiple objectives* without inventing a universal utility function. Distinguish non-dominance of a candidate from evidence that it is superior, and preserve complementary useful capabilities instead of flattening them into one overall ranking.

## Input contract

Accept alternatives, the owner's objective list and hard constraints, direction and units of each measure, per-option evidence and uncertainties, relevant preference or priority ordering if explicitly given, and the actual admissible set. Do not infer weights from presentation order or use cost/ROI as a scientific-value criterion in FSDP.

## Procedure

1. **Lock decision and feasibility.** Confirm the user needs a multi-objective decision or portfolio synthesis. Apply explicit hard constraints and domain authority first. An invalid or unauthorized action cannot become recommended merely by having high utility elsewhere.
2. **Name independent objective dimensions.** Separate correctness, scientific originality, practical usefulness, feasibility, robustness, secondary functional capability, commercial value and other axes *only as relevant*. Avoid double-counting correlated proxies as independent gains.
3. **Build an evidence-labeled matrix.** Keep units, direction, scope, evidence class and missingness per entry. `UNKNOWN` is not zero; incomparable qualitative claims are not exact measurements. Do not use invented numeric scores.
4. **Test scoped dominance.** `A` dominates `B` on the declared objective set only when `A` is at least as good on every decision-relevant dimension and strictly better on at least one, under comparable evidence and admitted feasibility. A missing or incomparable required dimension prevents full dominance; report any dominance on a named subset separately. Unknown or conflicting intervals prevent a firm verdict unless sound bounds establish the required relation. With uncertainty return `POSSIBLY_DOMINATES` or `INCOMPARABLE`, not a false winner.
5. **Check complements and dependencies.** Two candidates may supply different validated functions and be worth retaining together. A proposed combination must satisfy shared constraints; functional complementarity does not establish additive or synergistic performance.
6. **Use preferences only if supplied.** If the user states a lexicographic priority, apply it. If preferences are insufficient, report the conditional frontier and what preference would change the choice. Do not manufacture a single scalar optimum to make a polished recommendation.
7. **Keep attribution separate.** Two candidate outputs may be useful without evidence that their generating prompt/Skill was causally better. Scientific validity and method superiority remain independent judgments.

## Output contract

Return an objective-by-option matrix plus: `feasible_set`, `dominance_class`, `complementarity_or_conflict`, `hard_constraint`, `evidence_and_missingness`, `conditional_owner_preference`, and `next_decisive_question` if unresolved. Use `DOMINATES_WITH_EVIDENCE`, `NON_DOMINATED`, `INCOMPARABLE`, `DOMINANCE_UNRESOLVED`, `INFEASIBLE` and `PREFERENCE_DEPENDENT`. Explain why one option was excluded or retained. Read [objective matrix](references/objective-matrix.md) for a compact template.

## Illustrative bounded case

Two research approaches achieve the same valid headline answer but one yields a reusable lemma and the other yields an independent observation design. Preserve both secondary capabilities if substantive. Do not declare either approach generally more creative, assert that combined use improves model performance, or collapse FSDP research into financial ROI.

## Composition and authority

`be-creative` owns generating and developing alternatives; `target-first-inference` owns inference of a target or action ranking from partial observations; `fsdp-skill-evaluation` owns experimental claims about prompt/Skill improvement; data/product specialists own metric-backed business evaluation. This Skill owns **multi-objective synthesis of supplied alternatives**, not brainstorming, experiment design, launch authorization, project approval or automatic prioritization. Project-specific governing constraints still apply. Refer to [routing contrasts](references/routing-cases.md) when ambiguous.

## Optional v1.1 extension — paired scenario decisions and funding constraints

When supplied alternatives are business, service, exchange or operational policies with uncertain common exogenous worlds, use [paired scenario decisions](references/paired-scenario-decision.md). Do not use this extension for a routine ranking, market sizing, ordinary accounting, investment recommendation or scientific research-value scoring.

- Reconstruct each policy's own lawful history, commitments, capacity, service, utility and realized cash under the same exogenous world. Check nonanticipation and hard constraints before comparing. Compare full event-level cash prefixes against available financing; a profitable terminal state can be infeasible earlier. For policies whose actions depend on cash, reevaluate at the actual reserve level rather than reuse a ledger generated at another reserve. Do not merge escrow with available cash or assume timely collections. When importing accepted-order or basket results, bind the actual receipt revision/cutoff, currency and units, required service population, quote identities and settlement events to the policy history. A model-feasible basket is not a funded policy, and a valid acceptance projection is not a payment receipt. Do not use a narrower served population or an unresolved mandatory outcome as a comparable successful policy.
- Compare paired within-world differences, not merely marginal worst/best values. Separate worst-case service, profit, reserve, regret, and participant welfare as relevant. Do not invent probabilities, weights or independent worlds. If justified box-simplex probability bounds exist, compute exact expected difference extrema and retain probability witnesses; keep universal strictness, weak dominance, and distribution-dependent preference distinct. A sign-only strictness test is not a weighted objective.
- When evaluating a fixed finite bilateral trade rule, use [payment envelopes and obstructions](references/bilateral-payment-envelope.md) to bound feasible transfers, test DSIC/IR, calculate minimum worst subsidy, distinguish no deficit from exact balance, and identify the limited prefix-minimality bridge. This does not solve market mechanism invention or general equilibrium; defer that distinct construction to Market Mechanism Discovery where useful. Preserve distinct alternatives and scope failure claims.

Optional stdlib helpers: `python scripts/scenario_decisions.py examples/paired_sensitivity.json` and `python scripts/bilateral_thresholds.py examples/bilateral_subsidy.json`. Their input contracts and failure boundaries are in the linked references. These tools evaluate only declared finite ledgers/rules, not physical feasibility, source truth, market behavior, or actual investment returns. Do not invoke them when direct reasoning suffices. Use `python -B -m unittest discover -s tests` from the Skill folder for the bundled functional tests. Worked examples: [paired dominance](examples/paired_dominance.json), [cash and anticipation](examples/cash_and_anticipation.json), [cost cycle](examples/bilateral_cost_cycle.json).
