# Synthesize a class-invariant readout or certify its obstruction

## Receiving question and expressive boundary

Suppose a nonempty, explicitly admitted finite set of worlds has known integer primitive reading vectors r(w) in a common coordinate system and categorical targets T(w). A desired readout c dot r(w), with unrestricted rational coefficients c, must be constant within each target class and distinct across target classes. This requirement is stronger than ordinary identifiability: a readout can identify categories while taking several values within one category. Use the stronger requirement only when nuisance-invariant representation is actually useful, not as a mandatory target.

The primitive readings must be jointly meaningful on the same worlds and the coefficient grammar must actually permit the combination. If the primitive vector is already available, direct table lookup or another eligible decoder can be as good or better. The composite carries no information beyond that full vector. If it is to be acquired as a single new measurement, hardware, amplitude, precision, timing and feasibility are separate obligations. No new sensor is inferred from a formula.

## Exact theorem and construction

For each target class choose one representative. Form a matrix A whose rows are the differences of each remaining world in that class from its representative. Constancy within a class means A c = 0, since every within-class difference is a difference of two such rows. Compute an exact rational kernel basis b_1,...,b_k, scaling each vector to integers.

For each pair of distinct target representatives u,v, let d=r(u)-r(v). If every b_j dot d is zero, d is in the row span of A (the orthogonal complement of its kernel), and every invariant linear readout collides on this pair. This is a complete obstruction for the stipulated linear-invariant grammar. It may hold even when the entire primitive vector identifies the target. If r(u)=r(v) for any different-target worlds, the stronger raw-alias obstruction prevents ANY deterministic function of the primitive vector from distinguishing them.

Otherwise, for each representative pair the polynomial

    p_uv(t) = sum_j (b_j dot d) t^(j-1)

is nonzero of degree at most k-1. If there are P distinct class pairs, at most P(k-1) real values of t are roots of at least one polynomial; hence among the integers 0,...,P(k-1) at least one works. Choose one, set c=sum_j t^(j-1)b_j, and divide by the gcd and normalize its sign. Each within-class equation is retained because c is in the kernel, and every cross-class gap is nonzero. This proves necessity and sufficiency; it is exact linear algebra plus a finite polynomial-root bound, not an assertion of global scientific novelty. For a single target class the constant zero readout already suffices; an empty list does not.

The construction does not minimize coefficient magnitudes, number of active primitives, dynamic range, or physical error. The returned minimum inter-class gap g>0 can support a separate bounded-error check: if the actual absolute scalar readout error is bounded by E, then g>2E suffices for disjoint output intervals. With justified componentwise bounds epsilon_i on the same primitive errors, E=sum_i |c_i| epsilon_i is a sound bound from the triangle inequality. This does not establish error bounds, independence, sharpness under shared errors, or physical realizability.

## Positive and adverse cases

- Shared nuisance: r=(t+b,b) for t=0,1,2 and b=0,1; the target is the label of t. Neither primitive alone is both class-constant and separating. The construction returns c=(1,-1), producing readings 0,1,2. This transfers the shared-nuisance cancellation principle to a finite categorical target contract.
- XOR: r=(x,y) ranges over all two-bit pairs; T=x XOR y. Within-class differences span both coordinates. Every invariant linear scalar is constant globally, so no such readout can distinguish the classes. Yet the vector itself permits the nonlinear XOR decoder, and the linear scalar x+2y distinguishes individual worlds without being class-invariant. Do not misreport the stronger invariance obstruction as general nonidentification.
- Four different target labels on four two-bit vectors: neither coordinate alone separates all labels, but the combined scalar x+2y (or its coordinate-swapped version) does. Testing each kernel basis vector separately is insufficient.
- Two worlds with identical primitive vectors and different typed targets defeat every deterministic decoder; seek a genuinely new eligible observable or preserve ambiguity rather than renaming the old representation.

## Exact local helper

Input:
```json
{"worlds":[
  {"id":"a","target":"A","primitive_values":[0,0]},
  {"id":"b","target":"A","primitive_values":[1,1]},
  {"id":"c","target":"B","primitive_values":[1,0]},
  {"id":"d","target":"B","primitive_values":[2,1]}
]}
```
Run `python -B scripts/invariant_readout.py --input input.json`. IDs are unique nonempty strings; labels are nonempty strings, integers or booleans, compared type-sensitively; primitive coordinates are integer (not boolean) values of common nonzero dimension. The helper returns the kernel basis, rank, constructed normalized integer coefficients and exact readings and minimum class gap, or an obstructing pair and kind. The basis and pair certify the impossibility within this model; the basis is not a confidence estimate. Limit 64 worlds and 12 primitive coordinates; SEARCH_LIMIT is unresolved; INCONSISTENT_DATA means an empty list; INPUT_ERROR means invalid input. Arbitrary coefficient magnitude and unrestricted rational/real linear combinations are assumptions, not a model of constrained actuators or possible acquisition. If coefficients are bounded, normalized or restricted to a discrete feasible menu, a different exact solver is required.

Local checks include 256 seeded small models against an independent determinant-minor rank test of all pairwise differences, verifying all produced readings, kernel constancy and obstruction pairs; positive, nonlinear escape, raw alias, basis-combination and input-boundary tests. This is verified finite mathematical functionality, not native model-performance evidence.
