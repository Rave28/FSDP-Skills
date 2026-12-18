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

## Finite precision frontier

A missing-knowledge search need not identify the entire target exactly. With a nonempty admitted finite compatible world set W, integer scalar target T(w), and jointly eligible deterministic exact categorical readings q, define the worst remaining target width of a fixed panel S:

    width(S) = max over w,v in W with identical S-readings of |T(w)-T(v)|.

For each reachable record, the smallest worst absolute error of a real point estimate is half the width of its compatible target set, attained by the midpoint of the extreme values. Therefore the prospective minimax absolute-error radius is width(S)/2. This is not a probability interval, an estimator under other losses, or an action-specific risk guarantee.

For each pair define its difference mask D of readings with different typed outcomes. The pair survives S iff D and S are disjoint. Let F[M] be the maximum gap among pairs with difference mask contained in M (include self-pairs of gap zero). Start with exact-mask maxima, then for each bit b update F[M] from F[M minus b] when b belongs to M, retaining a maximizing pair. Induction over processed bits proves that the final F[M] covers exactly the subsets of M. Thus width(S)=F[all bits minus S], and the exact minimum at each cardinality follows by scanning masks. All optimal panel counts are retained along with one deterministic panel and its worst pair. A positive full-menu width certifies impossibility of smaller tolerances within this menu; it does not identify a physically available new reading. Seek a new jointly eligible observation that actually distinguishes the witness pair, and re-evaluate all rival pairs. Separating one worst pair alone is not enough to guarantee narrower width.

For n compatible worlds and m offered unused readings, mask construction takes O(n^2 m) categorical comparisons; subset maxima take O(m 2^m) updates, then O(m 2^m) bounded panel bookkeeping in this implementation. Memory includes O(2^m) stored maxima and witnesses plus the input. This is an arithmetic-operation description, not a measured speed claim or bit-complexity statement. Direct grouping by selected outcomes can be simpler for a small or known panel. No claim of novelty for the subset transform.

Run `python -B scripts/finite_precision_frontier.py --input input.json`. Use the same model/measurement/observation format above but with integer (not boolean) targets. Optional nonnegative integer `tolerance` refers to WIDTH (absolute-error radius is half this width). All candidate outcomes are required for every supplied model; already observed features are filtered before design and do not count as new acquisitions. The method assumes static worlds and that all supplied readings are jointly eligible and available by the relevant deadline, not that a possible measurement grants permission. At most 256 supplied models and 16 unused readings; cap returns SEARCH_LIMIT, empty compatibility INCONSISTENT_DATA. FRONTIER_FOUND reports a row for every exact count, one optimal panel, number of tied optimal panels, worst width, a compatible pair attaining it (self-pair allowed at zero), exact rational minimax absolute error, strict improvement counts and full-menu irreducible width. Optional minimum_count_for_tolerance is null if unattainable. Width need not imply every intermediate value is attainable.

Example A: on two hidden binary variables x,y, target 10 times XOR(x,y). Reading either alone leaves worst width 10, both reduce it to 0. A direct target reading, if eligible, reduces the minimum count to one, so do not prescribe recombination where direct evidence suffices.

Example B: targets 0,2,10,13; one offered binary cluster reading splits them into {0,2} and {10,13}. The worst width decreases from 13 to 3; exact recovery is impossible, but a width tolerance of 3 is met. A tolerance of 2 is not attainable by this menu.

The local suite uses 512 seeded models/menus compared with independent direct grouping over every subset, witnesses replayed, explicit XOR/direct shortcut, irreducible floor, typed observations, invalid inputs, and a 16-reading tie-count case. This is conditional finite mathematical and software evidence, not a measured model improvement.
