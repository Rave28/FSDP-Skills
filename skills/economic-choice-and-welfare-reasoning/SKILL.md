---
name: economic-choice-and-welfare-reasoning
description: Construct and challenge economic preference, budget, demand and welfare
  arguments from explicit choices and feasible alternatives. Use for revealed preference,
  stable-utility rationalization, affordability-cycle contradictions, ordinal partial
  welfare comparisons, compensated versus uncompensated choices, and discriminating
  economic observations when preference or budget ambiguity matters. Separate individual
  model consistency, identified preference, cardinal utility, interpersonal welfare,
  causal demand and actual market behavior. Not routine financial arithmetic, investment
  advice, strategic equilibrium, market-mechanism invention, or normative authority
  from a utility function.
---

# Economic Choice & Welfare Reasoning v1.1

Start with the actual decision-maker, good/service definitions, quantities, prices, full feasible menus, budget, dates, available information and target comparison. Distinguish observed choices from assumed preferences; check changes in product quality, rationing, household composition, liquidity, information and latent regimes. Do not infer utility from prices alone or treat different households/times as one stable agent without evidence.

## Recover what choice reveals

- For a finite dataset with common stable locally nonsatiated preferences, strictly positive prices and linear exhausted budgets, construct affordability relations. An observed bundle reveals weak preference over alternatives affordable in its actual budget; strict affordability reveals strict preference under local nonsatiation. Close the weak relation transitively and search for a cycle containing a strict edge (GARP violation). Return the actual sequence of observed menus and expenditure gaps, not a generic irrationality label. Observations with unmodeled constraints, errors or changing preferences require a different test.
- If GARP holds, construct positive slopes and utility levels satisfying Afriat inequalities, then an explicit monotone concave piecewise-linear utility rationalizer. Verify every inequality and observed optimality. A rationalizer proves existence, not recovery of the true utility, unique marginal rates, cardinal scale, latent preferences or general out-of-sample demand. Keep equal-expenditure ties distinct from strict preference.
- For counterfactual welfare or demand comparisons, derive which relations follow for all compatible preferences. A chosen rationalizer can give an example, not an identified comparison. Construct rival rationalizers or a new feasible choice question where partial ordering matters. Distinguish equivalent/compensating variation, income effects, compensated substitution, and welfare only after specifying the relevant budget and reference utility. Do not infer a causal price effect from observational demand without identification premises. Keep distributional effects and ethical priorities separate; avoid interpersonal aggregation of arbitrary ordinal utility values.
- In practical designs, use actual feasible alternatives (budgets may include discrete availability and nonprice constraints) and compare interventions on common exogenous conditions while allowing endogenous choices to change. Distinguish stable-model feasibility from behavior in an actual market or institution. Use market data and evidence when needed, no invented demand parameters.

## Optional exact helper

Read [revealed-choice contract](references/revealed-choice-contract.md). Run `python -B scripts/revealed_choice.py examples/consistent.json`. Mode `rationalize` returns exact GARP violation witness or a constructive Afriat utility and slope certificate for small rational budget datasets. Mode `verify` checks a supplied certificate without reconstruction. `examples/violation.json` and `examples/ties.json` illustrate strict cycles and ties. Optional query bundles produce values under the constructed rationalizer only. Standard library; no market data retrieval, estimation from noise, utility fitting across agents, general welfare optimum, pricing recommendations or policy authority.

Use Strategic Game & Equilibrium for interactive incentives, Market Mechanism Discovery for allocation/payment rules, Causal Effect Identification for causal demand effects, Multi-Objective Decision Lens for multiple stated objectives, and Normative & Institutional Reasoning for rights and policy legitimacy. Return the exact behavioral assumptions, relation or counterexample, feasible rationalizer/identified subset, unresolved comparisons and useful additional observation. Preserve the distinction between explanation and prescription.

## Optional cumulative operation: Joint counterfactual choice profiles

Read [Joint counterfactual choice profiles](references/joint-choices.md) when the target changes across jointly possible worlds or offered profiles. Run `python -B scripts/joint_choices.py examples/joint-offers.json` for the exact bounded helper. Preserve shared uncertainty and do not substitute independently feasible marginal outcomes for one jointly feasible result. Use the original helper when the added operation is unnecessary.
