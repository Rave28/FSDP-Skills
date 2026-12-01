# Original-semantics bridge contract

## Purpose

An abstract discovery is not automatically a discovery in the original system. Distinguish three tasks: (1) defining a useful intermediate object, (2) proving an assertion about it, and (3) proving the assertion applies to the original system under the actual quantifiers. Do not confuse the third with a generic truthfulness stamp.

## Basic notation

Let `X` be the original admissible objects or states, `A` an abstract domain, `alpha: X -> A` a defined observation or representation, and `gamma(a)` the admissible original objects represented by `a` (where meaningful). Let `H_X` denote original assumptions and `H_A` the abstract assumptions.

- **Universal property:** To conclude `forall x in X: P_X(x)` from an abstract property, prove an implication with the right domain: `H_X(x) -> H_A(alpha(x))` and `H_A(alpha(x)) and P_A(alpha(x)) -> P_X(x)`. Mere proof of `P_A` without this bridge does not suffice.
- **Existence:** An abstract witness `a` establishes an original witness only if one can *construct* or prove existence of `x in X` with `alpha(x)=a` and the required property. A nonempty abstract class can be unreachable or inadmissible.
- **Transition/path:** `x ->_X y` implying `alpha(x) ->_A alpha(y)` is an overapproximation useful for proving absence of bad abstract paths, but it does **not** guarantee that every abstract path is realizable. Prove an explicit path-lifting property or supply compatible intermediate representatives.
- **Optimization:** Check both feasible-set relation and objective relation. Exact values, argmin sets, and feasible actions are different targets; preserving one does not imply preserving all. State inequality direction when bounding with a relaxation.
- **Probability/statistical observation:** Distinguish distributions, coupling assumptions, nuisance, identifiability and estimability. Equal means, deterministic estimates or matching simulators are not sufficient bridges.
- **Physical intervention:** Establish feasible preparation, units, measurement access, sensor/time availability and bounded/noisy claims as appropriate. A theoretical abstract sensor does not imply a realizable instrument.

When the source and target are distinct disciplinary theories, provide a domain/operation-preserving map and identify what is not preserved. An analogy is permitted as idea generation; label it `ANALOGY`, never a proved transfer.

## Minimal evidence grades

- `ORIGINAL_SUPPORTED`: original-domain implication/witness and proof checked within clearly stated assumptions.
- `ABSTRACT_ONLY`: result holds or is derived only in the intermediate model.
- `CONDITIONAL_BRIDGE`: original result follows assuming a specified unverified bridge lemma.
- `REFUTED_LIFT`: an admissible counterexample violates the proposed bridge.
- `OPEN`: the claim or its bridge is unresolved.

Separate evidence type (`DERIVED`, `FINITE_CHECK`, `SOURCE_REPORTED`, `EMPIRICAL`, `UNVERIFIED`) from these conclusion grades. The label `ORIGINAL_SUPPORTED` is not an external certificate or an assertion of novelty.
