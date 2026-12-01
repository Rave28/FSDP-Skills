# Inventive operators — optional repertoire

## 1. Find the coupling, not a slogan

A statement such as "more X reduces Y" is not a contradiction until the desired ranges, operating state, and common design variable or physical relation are specified. If different states are involved, distinguish a feasible policy that selects a mode from a design that requires hidden future information. If there is an inequality bound, identify its quantifier, admissible class and tightness. A redesign can expand the architecture without changing the user's requirement. If the requirement changes, label the alternative goal.

## 2. Reassign what performs the function

TRIZ separation is a useful prompt for exploring a shared role, not a guarantee of feasibility. A structural part may provide equilibrium load support while a distinct property controls response to perturbations; an information service may distribute a validated relation rather than expose every raw datum. Ask which part provides each behavior and how they interact. Distinguish nominal behavior from variations, operating modes from switching transients, and useful abstraction from lost information. When controls become coupled elsewhere, diagnose the new bottleneck rather than claiming the original tradeoff disappeared universally.

## 3. Expand the design space when needed

In the spirit of C-K theory, distinguish selecting a value within an existing object description from adding a previously absent property or operation. Identify the unresolved knowledge required to realize the expanded concept. Search for a mechanism with that role only when needed; neither a concept nor a source analogy proves implementation. Keep credible known adaptations and long-horizon concepts, including cases where no immediate experiment exists. Do not require each idea to be unprecedented.

## 4. Compose alternatives with full constraints

For a multi-function system, choose alternate realizations per function and map interfaces. Eliminate direct incompatibilities, but test the complete configuration: cumulative power, shared timing, joint information, structural interference and authority. A resource consumed by several components cannot be counted independently. A paired consistency table can prune candidates, not prove global feasibility. Compare a simple complete design before expanding the morphology.

## 5. Keep a rival and an escape boundary

Try the existing design under its strongest credible conditions; reject a fabricated gap. If an alleged limitation is due to a missing check, do the check or state the missing observation. When the current design has a hard obstruction, see if a lawful new architecture makes a witness possible without dropping the target. If not, explain the obstruction and the closest useful conditional route. When evaluating an invention, check at least the limiting condition most likely to defeat its claimed capability, not an exhaustive generic checklist.

## Failure-domain engineering (optional)

When the bound is driven by errors that accumulate across operations, locate the physical or logical unit that can fail, which errors can co-occur, and which are visible to the downstream function. Compare composing before aggregation with aggregating before composition; shared nuisance terms may admit a different order, but only under a justified common model. Explore a real operation that moves the relevant failure boundary, a different measurement or information architecture, or selective answers certified for the required target, which need not identify the full state. Preserve an explicit unresolved exact target; only use a nonempty exact or sound outer set of compatible states for a common-action guarantee. Keep any changed guarantee explicit. A union bound can prove sufficiency, not necessarily sharpness: lift candidate ambiguity back to jointly admissible raw states if claiming necessity. Merely calling separate operations one transaction, or inferring common drift from their agreement, does not reduce the allowed errors. A simpler repair or robust direct solution remains valid.

## Design roots and scope

- Hatchuel & Weil, C-K design theory: an advanced formulation (2009), https://doi.org/10.1007/s00163-008-0043-4 — concepts and knowledge co-expand; the simplified operator above is an adaptation.
- Towards a formal definition of contradiction in inventive design (2012), https://doi.org/10.1016/j.compind.2012.01.001 — distinguish action parameters and evaluated consequences.
- Dorst & Cross, Creativity in the design process (2001), https://doi.org/10.1016/S0142-694X(01)00009-6 — co-evolution of problem and solution; changing owner requirements is not silently authorized.
- Sio, Kotovsky & Cagan, Fixation or inspiration? (2015), https://doi.org/10.1016/j.destud.2015.04.004 — human design examples can narrow variety while improving novelty/quality. Do not infer a GPT effect directly.

These are optional intellectual operations, not a reproduced method-benefit experiment. Use direct reasoning when adequate.


## Fault-tolerant decision composition (optional)

When the goal is to choose a functioning option rather than identify the failed one, combine the raw fault model with the acceptable action sets. A decoder that returns only a unique state or abstains can destroy an otherwise valid decision. For example, four possible fixed failed routes carry distinct two-bit labels. With at most one corrupted bit across both tests, the complement of the received word is a route that cannot be the failed route. The failure remains ambiguous. This conclusion is invalid if the fault changes during testing, both bits can be corrupted, or the tests change the relevant capacity. For two required functioning routes, a different information target and bound are needed. Recheck whether tests are jointly realizable; names or groupings do not establish a common block budget. If the original goal is exact diagnosis, do not substitute safe action as a success.

Overlapping acceptable-action sets need not form a partition. Test their full intersection over the compatible states, including higher-order incompatible subsets. If the simple direct solution already works, do not add this operation.

## Order-sensitive invention (optional)

When one operation changes another's feasible input or available resources, represent its observation and state transition separately. An informative test may consume the very object needed for the subsequent function. Consider an authorized preparation, protective copy, staging step or reversible transformation before the test; compare against the strongest direct route and keep the original acceptance conditions. A failed current-state check rejects the proposed immediate action, not necessarily every admissible descendant. Do not revive a branch if a proved invariant or a complete reachability argument excludes all allowed completions. Never assume preparation can recover an irreversibly lost resource or access future observations.

For example, with unique lineages that can be copied before an irreversible inspection, knowing that a destroyed original was healthy does not make it usable. A surviving copy with the same lineage may retain the function, but does not add an independent identity or remove its inherited defect. If the requirement is the original object itself, substituting a copy changes the target. The distinction is useful in resource-consuming measurement, version migration, research screening and staged design; it is not a claim that backup or destructive testing is always desirable.

## Resolve-or-prepare exploration (optional)

Use when the incumbent succeeds but its own feedback hides the difference between plausible mechanisms, or when no safe one-step test guarantees a useful distinction. Keep the compatible worlds, the currently available actions and the successor state together. A useful probe may give a terminal answer on some outcomes and prepare a state permitting a stronger probe on all ambiguous outcomes. A finite decreasing integer rank on every nonterminal successor certifies eventual resolution; if no rank is available, report the actual conditional progress rather than asserting a guarantee. For a finite exact transition graph, compute the states that can reach a terminal decision by a safe action for every possible outcome. An empty compatible set means model mismatch, not successful discrimination.

Illustration: x_next=x/2+s*v+w, s in {-1,+1} fixed, |w|<=e, |x|<=X, |v|<=V, exact observation. With X>=2e the incumbent v=0 is safe for both signs and reveals neither. At X=2.5, e=1, V=2, x=2.5, the largest safe input is 0.25, too small for guaranteed one-step separation. Its still-common outcomes obey |x_next|<=2. Subsequent maximal safe probes shrink the worst ambiguous radius by 0.5 until it is below 1, permitting a decisive probe. The five-step worst-case sequence 0.25, 0.5, 0.75, 1, 1.25 with early stopping also works. This is a conditional scalar result, not a general optimal control algorithm. At X=2e or V<=e, common histories can persist forever in this model. A probe that changes the underlying mode, consumes resources, or has unknown measurement error needs a different successor model. Do not equate repeated incumbent success with rival failure; do not force probes where a direct answer or a robust common action already suffices.

