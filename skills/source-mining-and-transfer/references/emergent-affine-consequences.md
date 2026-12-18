# Discover coalition-emergent affine consequences

## Receiving problem

Suppose the user's question is not a particular target value, but which new mathematical relationships become available when several compatible pieces of knowledge are combined. Take a complete, nonempty, finite admitted universe W of original-world identities; a declared feature vector f(w) of integer entries for each original world; and source constraints S_i contained in W. A source's allowed-world list must be exact for this representation. The same feature definitions, original-world identities, population, versions, regimes and applicability must be justified across sources before applying the helper. Different sources need not be independent. No statistical source weights, empirical confidence, external source validation or real permission go into this model.

The space of affine equalities for a consistent coalition C is K_C = {a : a dot (1,f(w))=0 for all w in W_C}, where W_C is the intersection of the admitted source subsets (W_empty=W). Use a declared feature library: original coordinates, or lawful precomputed functions of them, with sound original-world meaning. An equality in this feature library is not automatically a physical conservation law, a general nonlinear theorem, or a causal claim.

## A stronger test than “the equation was absent from each source”

For C nonempty and W_C nonempty, all proper subcoalitions are also nonempty. By monotonicity of intersection the proper-coalition equality spaces are contained in K_C. Let

    L_C = sum over i in C of K_(C without i).

Every proper subcoalition's space lies in at least one of these immediate predecessor spaces, so L_C exactly equals the span of all proper-coalition affine equalities. The increment is the quotient dimension dim(K_C)-dim(L_C). For a singleton this compares with the background universe; for order two or more it discovers higher-order equality consequences, relative to linear recombination of all proper subcoalition equalities. This is deliberately stronger than checking whether a proposed equality appeared in any one source. It is deliberately weaker than a claim of logical novelty under unrestricted proof systems: the original constraints do imply the equality.

Compute K_C by exact rational nullspace of the constant-augmented feature rows of W_C. Reduce the rows spanning L_C, and extend that basis with vectors from K_C until the full dimension is reached. Normalize the added vectors to primitive integer coefficients. A choice of basis is not unique; the quotient dimension and quotient space are invariant. The returned representatives may include background equations in different linear combinations. They are not claimed to be the sparsest or most interpretable equivalent equations. By induction, background plus the new bases of all subcoalitions reconstruct K_C. Do not sum dimensions across incomparable coalitions and interpret them as globally independent scientific laws.

For each returned vector a, construct:
- a direct check that it vanishes in every compatible original world;
- for each omitted source i, a concrete world in W_(C without i) with nonzero residual, proving that dropping any source destroys this particular equality;
- a dual vector z which annihilates L_C and every other selected new representative, but has nonzero dot product with a. If a were in that span, this nonzero dot product would be impossible. Thus the dual certifies independent quotient contribution. The dual is an algebraic certificate in coefficient-space dual coordinates, not an original-world feature vector or feasible physical state.

If W_C is empty, report inconsistency, not an infinite set of useful vacuous equalities. An inconsistent subset does not imply that any particular source is wrong. Every consistent coalition remains available for analysis. The procedure is exhaustive within the specified finite worlds, source coalitions and affine feature grammar. Non-affine relations may be missed unless a justified lifted feature is supplied. Restricted observations and external evidence are not silently added. Do not assert a global scientific novelty or a measured improvement in model reasoning.

## Contrasts

1. Take binary x,y. A excludes (1,1), B excludes (0,0). Neither remaining three-point set has a nontrivial affine equality, but their intersection enforces x+y=1. The quotient dimension is one. The stronger premise is the exact support, not just a pair of independently inferred averages.
2. A enforces x=y, B enforces y=z on the binary cube. Together x=z follows, but it is a linear combination of the two equations. K_AB has dimension two and L_AB also dimension two, so the additional quotient dimension is zero. The conclusion is useful, not a genuinely new independent affine relation in this grammar.
3. In the example three sources each exclude a distinct off-line world from {(0,0),(1,0),(0,1),(1,1),(2,1)}. Every proper subcoalition retains two points with y=0 and at least one point with y=1, so its augmented feature rank is three and it has no nontrivial affine equality. Only all three constrain y=0, giving a one-dimensional increment. Dropping any source restores its omitted witness. This provides an exact finite constructive model of three-way complementarity, not a report of actual observations.

## Input/output and local verification

Run `python -B scripts/emergent_affine_consequences.py --input examples/three-source-emergence.json`. Input keys: features (1..12 distinct nonempty names, not "constant"); worlds (1..128 records, unique id, integer values aligned to features with magnitude at most 10^9); sources (1..8 records, unique id, duplicate-free list allows of known world IDs, possibly empty). Names have maximum length 100. The helper supplies the constant feature automatically. Output lists all nonempty source coalitions, their consistent world counts, invariant and inherited span dimensions, new basis and certificates, or an explicit inconsistent status without an invariant basis. Background basis is returned separately. Limits bound the finite search (at most 255 nonempty coalitions), not a performance guarantee. Invalid input is rejected; no automatic sampling or dimensional truncation.

The six local tests cover pair and triple emergence, linear recombination, background/redundant constraints, contradiction, and 256 seeded exact models using a separate fraction-free rank and row-space intersection oracle. They replay original worlds, deletion witnesses and dual independence. Source Mining and Transfer owns the cross-source operation; source validation, fixed-target inference, and proof lifting remain with their actual owners. This adds a discoverable mathematical consequence family, not a duplicate of a target-selected sensor, ordinary relation fitting, or a newly installed Skill.
