# Target-first inference and finite design contract

## Target and compatibility

For a declared admissible class X, observation relation R and observed d, define C(d)={x∈X:R(x,d)}. This may include nuisance parameters and bounded errors. Check nonemptiness before making identification claims. The exact target set is {T(x):x∈C(d)}. A useful property can be constant even if the target value or state is not; name which property is certified. An outer bound containing zero cannot certify a strict sign, but may be too loose to decide the true set's sign.

Example: x1,x2≥0 and x1+x2=0 identifies x1=0. A nullspace witness for an unrestricted linear system is invalid if it violates these constraints. Conversely, x1+x2=1 with nonnegativity yields x1∈[0,1]; it does not identify x1. Do not silently add nonnegativity merely to get an answer.

## Finite helper: input and use

Run `python scripts/finite_target_design.py --input case.json` from this skill's directory. It prints JSON and exits 0 for analyzed cases, including inconsistency and ambiguity. Input errors print JSON to stderr and exit 2. It does not write or modify input files.

Input example:

```json
{
  "models": [
    {"id": "00", "target": 0},
    {"id": "01", "target": 1},
    {"id": "10", "target": 1},
    {"id": "11", "target": 0}
  ],
  "measurements": {
    "A": {"00": 0, "01": 0, "10": 1, "11": 1},
    "B": {"00": 0, "01": 1, "10": 0, "11": 1}
  },
  "observations": {}
}
```

Each model needs a unique nonempty string ID and target label. Each measurement must define exactly one outcome for every model. Observations are supplied measurement names and outcomes. Labels may be nonempty strings, integers or booleans, compared with type-sensitive equality. `true` differs from `1`; rational strings `"1/2"` and `"0.5"` are different labels, not automatically equal numbers. Floats, null and container labels are rejected. Canonicalize semantically equivalent labels deliberately before use; never claim semantic novelty from different encodings.

The tool accepts at most 256 models. Design enumeration is limited to 16 remaining measurements. Beyond this limit it may still detect an unsplittable target pair, but otherwise returns SEARCH_LIMIT with joint separability, not a proven minimum. This resource limit is not a scientific impossibility result.

## Exact meaning of the design

After filtering by existing observations, a fixed measurement subset identifies the target exactly when every pair of compatible models with different targets is separated by at least one chosen measurement. Necessity: an unsplit pair produces the same data and different targets. Sufficiency: each resulting observation class contains only one target value. The helper enumerates subsets by cardinality and stops at the first satisfying this criterion. Therefore its returned cardinality is minimal among the supplied measurements for the supplied compatible models. It returns one solution, not every minimum.

This is a worst-case nonadaptive categorical design with known deterministic measurement maps. It assumes the listed measurements can be jointly performed under the same model. Physically incompatible experiments, state-changing actions, stochastic sampling, noise, sequential intervention policies and experimental feasibility are not solved. Include nuisance alternatives explicitly if they belong to the finite class. An incomplete model list can make a false real-world identification look true in the list.

In the XOR example, neither A nor B alone identifies the target, while the pair does. If an additional feasible measurement directly returns the target, that single measurement is sufficient and minimal. This shows why complementary design and direct-target design must both remain eligible; it does not establish a new scientific phenomenon or a prompting advantage.

## Interpret the statuses

- INCONSISTENT_DATA: no listed model matches the observations; do not return a recovered target.
- TARGET_IDENTIFIED: all remaining models share one target; no extra measurement is needed for that question.
- TARGET_AMBIGUOUS with MINIMUM_FOUND: a minimal offered subset identifies the target; use only if jointly feasible.
- TARGET_AMBIGUOUS with IMPOSSIBLE_WITH_OFFERED_MEASUREMENTS: a supplied witness pair remains unsplit even jointly. This is not impossibility under every conceivable instrument.
- TARGET_AMBIGUOUS with SEARCH_LIMIT: full offered data would distinguish targets in the supplied list, but minimum-size search was not performed.

## From exact to robust discrimination

With deterministic observation uncertainty sets O(x), disjoint O(x) and O(y) allow guaranteed discrimination of those two models; intersection gives an ambiguous possible observation. A nonzero gap between ideal signals is insufficient if error/nuisance sets overlap. With probability distributions, overlapping support does not make all statistical inference impossible; specify repetition, dependence and error criteria before proposing a statistical guarantee.

A pointwise target answer, a global injectivity theorem, an exact minimum design and a stable estimator are different results. Preserve each with its own assumptions. A financial cost criterion is not used; measurement count here is the scientific design question.

## Checks actually run for this implementation

Nine unit tests passed on 16 November 2026, including an independent partition-based oracle over 512 three-model binary cases, zero-single-gain XOR, a direct-target shortcut, target identification without full state identification, contradiction, unsupported inputs, typed labels and the explicit search limit. The alternative oracle is separately formulated code in the same session, not independent empirical evidence. These are finite software checks; the exact criterion has the proof above. No isolated model-benefit trial or hardware experiment was run.
