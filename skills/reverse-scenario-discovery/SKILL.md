---
name: reverse-scenario-discovery
description: 'Plain language: work backwards from a desired or feared outcome to find what events, decisions, or shocks could produce it. Construct admissible precursor states, shocks, decisions and mechanisms that could produce a specified outcome. Use for backward reachability, reverse scenario construction, jointly feasible causal pathways, outcome-conditioned trajectories, necessary precursors and discriminating early indicators. Preserve forward dynamics, common latent variables, timing and scenario coverage. Do not use merely to forecast forward, attribute an actual historical cause, conduct a generic premortem or design a robust policy unless backward construction is the requested operation.'
---

# Reverse Scenario Discovery — v1.2-local

Own constructive reasoning backward from an outcome. Produce genuinely possible histories or scoped obstructions, not just plausible stories or lists of risk factors. When forward dynamics are unavailable, develop candidate mechanisms and explicitly conditional scenarios instead of pretending that the set of admissible histories is known.

## Define the outcome and admissibility

Specify the target event or property, its time window, the horizon, and the relevant initial, boundary and transition conditions. Identify permitted actions, observations, disturbances, resource constraints and persistent parameters. Distinguish a fixed policy from existentially allowed control sequences, alternative policies and an unknown historical decision process. Use the relevant project or domain semantics without importing unrelated project restrictions.

When the target is an observed event, preserve the difference between reaching the event in a candidate model and establishing which mechanism actually generated it. Do not infer probabilities from admissible possibilities. Preserve the declared regime, including any intervention, and the same shared world identity across its trajectories.

## Construct predecessors

Work backward through the transitions, retaining constraints needed for forward feasibility. For a simple finite-state system, use preimages of the target and iterate through time. For systems with memory, hidden parameters, coupled actors, delayed effects or partial observation, include the relevant history and persistent variables; do not independently rechoose a supposedly fixed parameter at each step. Use inverse constraints, symbolic equations, causal mechanisms, reachability sets or suitable search methods. Backward construction need not invert a many-to-one transition uniquely.

Retain rival routes that differ in mechanism, not only in superficial labels. Seek a forward-consistent witness under each useful candidate route. Identify intersections of constraints, necessary precursors, sufficient combinations under stated conditions, mutually exclusive pathways and optional design choices. A necessary precursor need not be sufficient. A local minimum of a shock combination need not be a global minimum. Distinguish existence of one trajectory from a universal guarantee, and from the existence of one implementable policy across possible worlds.

If the outcome is unreachable under a justified model, establish the obstruction with an exact argument or a sound outer reachability bound. A search that found no path is not such a proof. When exploration is incomplete, preserve the positive witnesses and report inner or unknown coverage. Read [backward construction patterns](references/backward-construction.md) when the model requires coupled or multi-stage reasoning.

## Turn histories into useful distinctions

Identify a consequential early observation, hidden shared dependency or control point that separates important rival histories. A separating indicator must be available before the decision it is meant to support; if it is only retrospective, label it accordingly. Derive the conditions under which an indicator is necessary, sufficient or merely suggestive. Explore a new explanation, precursor combination or feasible preventive mechanism when useful. If prevention is requested, pass the actual uncertainty and action constraints to direct policy reasoning or Robust Intervention Designer; do not treat a list of adverse trajectories as an exhaustive adversary.

When the goal is an anticipatory warning, use the [precursor-window construction](references/backward-construction.md#6-derive-a-detectable-precursor-window-from-the-event-optional) to derive an event-conditioned observable time band, then account for sampling gaps, error, delivery latency and the benign comparison class. Distinguish an actual negative observation from a quiet event stream, and a timely necessary warning from prediction of inevitability.

Deliver the target, relevant model and regime, one or more distinct forward-consistent scenarios or a scoped obstruction, coverage and what makes them possible, optional discriminating observations or preventive questions, and remaining uncertainty. Read [semantic interoperability](references/semantic-interoperability.md) for consequential handoffs; preserve the shared parameters, policy and coverage rather than only the endpoint.

## Certify a finite early discrimination frontier

For a complete layered persistent-world graph and an event occurring within declared time layers, construct exact event/non-event backward viability and paired equal-delivered-record prefixes. Use [precursor frontier](references/precursor-frontier.md) and `python -B scripts/precursor_frontier.py examples/late-separation.json`. Return the first time at which no two complete opposing-outcome histories share a record, or a forward-valid rival pair at each ambiguous time. Keep dead ends, empty event/non-event classes and search-limit holds distinct. This is an outcome-conditioned history contrast, not sensor selection, a probability, or policy synthesis.

## Additional trajectory and domain boundaries

For path-dependent or cyclic systems use valid time-indexed histories or justified fixed-point semantics. Keep the event-conditioned and unconditional admissible sets separate. For likelihood claims supply a probability model, not a count of sampled paths. Across policies justify common exogenous worlds while allowing endogenous histories to differ. Read [trajectory and coverage cases](references/trajectory-contract.md) for the preserved alternate coverage formulation and coupled inventory example. Return one consequential next scientific or design question when useful. Target-First Inference owns inference from data; domain-specific models and actual native authority remain controlling. In REFLEX, do not create an alternate canonical writer or present LAB trajectories as empirical predictions.

## Boundaries

Premortem explores possible failure modes of a plan; Temporal Attribution Auditor assesses timing needed for an actual attribution; Obligation Graph Router traces logical prerequisites; Robust Intervention Designer constructs feasible policies. This Skill owns outcome-conditioned construction of admissible predecessor histories across domains. A forward-feasible counterfactual is not an established historical cause, empirical forecast or permission to intervene. Do not force all scenarios through a fixed audit or a new experiment.
