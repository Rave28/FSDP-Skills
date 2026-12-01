# Discipline-specific audit probes

Load only relevant sections. These are targeted counterexample and proof obligations, not a license to invent calculations.

## General mathematics / proofs
- Write the formal statement with all quantifiers and domains (finite/infinite, real/complex, compact/noncompact, interior/boundary, arbitrary/eigenstate, positive/indefinite).
- Identify each lemma, its proof versus an invocation, and the first inference not established by preceding facts.
- Try zero, one, two degrees of freedom; degenerate, extremal and rank-deficient examples; direct sums/products; constant coefficient and singular limits.
- Distinguish a statement valid in one normalization or regularity class from a universal claim.
- For PDEs: exact principal symbol; elliptic/hyperbolic signature; weak vs classical solutions; existence, uniqueness, initial/boundary data, continuation, conservation, and numerical discretization.
- For topology/category transfer: define underlying topological space/category, morphisms, coefficient system, topology and invariant; demonstrate nontriviality rather than assuming a degenerating metric implies a cohomology class.
- For statistics/optimization: distinguish necessary/sufficient; feasible vs optimal; local optimizer vs global certificate; relaxation bound vs realizable model; distinguish likelihood support from proof.

## Field theories / modified gravity
- Specify metric signature; X definition; kinetic sign; Planck mass normalization; action and stress tensor.
- Vary the action independently. Check factors of 2 and integrations by parts. Re-linearize equations to obtain perturbation coefficients instead of copying from a different convention.
- Test free-field limit and weak-coupling limit; verify that wave signs yield physically correct dispersion.
- For screening: show suppression of an observable fifth force at *fixed source strength*; avoid equating large kinetic coefficient with physical screening without a sourced solution.
- Do not infer a horizon from a vanishing local propagation speed or a permanent topological defect from a singular limit.
- Do not infer global ring/binary behavior from local Hessian algebra. Require a full sourced boundary-value problem and branch continuation.
- Separate static response from retarded radiation, energy flux, backreaction, and nonlinear matching.
- Check UV/EFT control, positivity assumptions if relevant, parameter constraints and known observational limits; avoid claiming phenomenological viability from a toy calculation.

## Cosmology / astrophysics
- Check homogeneous Friedmann + scalar equations with consistent conservation/exchange and matter-frame conventions.
- Match energy density, scalar effective mass, potential derivative, Hubble scale, and proposed freeze/thaw condition simultaneously.
- For early transient components, check both producing the early peak and eliminating residual late-time energy; include field-excursion and positivity conditions.
- Compute perturbation growth and sound speeds separately from background expansion; a screened scalar need not decrease S8 by default.
- Identify degeneracies with LCDM/known alternatives; fit to current datasets only if likelihood, priors, calibrations and chains are available.

## Quantum information / quantum gravity
- Verify Hermiticity, positivity, trace 1, correct partial trace ordering, Schmidt/entropy spectra, subsystem definitions, CPTP maps and admissible operations.
- Do not infer an additive pairwise-mutual-information monogamy bound from collective mutual information or CKW concurrence monogamy.
- Test GHZ/classical correlated, XOR, Bell pair, fully separable, highly mixed, rank-deficient, and local-unitary-equivalent control states.
- Distinguish entanglement across a cut, genuine multipartite entanglement, PPT/NPT, and separability. PPT is necessary but not sufficient for general 2x4 bipartitions.
- A positive conditional entropy witness can imply coherent-information certification if the algebra supports it; compare against complementary-measurement uncertainty bounds and purity based methods before asserting uniqueness.
- Distinguish a local correlation descriptor from a gauge-invariant geometric observable. Local entropy values need not reconstruct quantum state or geometry.
- Analyze if distinct graphs lead to identical reduced states; additional graph nodes alone do not establish independent state-family testing.
- Finite-shot entanglement certification must account for measurement restrictions, training/test separation, selection, calibration and confidence/power distinction.

## Non-Hermitian / geometric spectral proposals
- Derive the operator and spectral boundary conditions from a specified physical model rather than postulating a convenient 2x2 matrix.
- Check discriminant plus defective eigenspace, not just coincident eigenvalues. Separate spectral monodromy from real-time transition amplitudes.
- Specify actual independent control coordinates. If (a, dot b) is used, differentiate b(t) before claiming a loop.
- Define eigenbundle, connection, gauge transformations and regularity. A one-parameter exactly retraced smooth connection has identity holonomy.
- Nonzero holonomy alone does not imply quantized energy, a permanent defect, symmetry violation or gravitational phase transition.
