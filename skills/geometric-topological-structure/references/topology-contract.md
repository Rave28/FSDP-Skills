# Finite topology and affine contract

## Exact homology

For an abstract finite simplicial complex K, take every nonempty subset of every declared simplex. Work over F2, so signs are immaterial. In unaugmented homology D_k maps each k-simplex to its codimension-one faces; D_0=0 and D_4=0 for dimension <=3. D_{k-1}D_k=0. Kernel and boundary bases come from exact binary elimination. beta_k=dim C_k-rank D_k-rank D_{k+1}. Extend a boundary basis by cycles; solve dual equations annihilating every boundary and pairing as the identity on the chosen cycle basis. These independently inspectable cycle/cocycle pairs show nonbounding and independence. Euler characteristic is a consistency check, not a complete invariant.

For inclusion K subset L embed each source cycle into L's chain coordinates. Compute rank of span(B_k(L), included source cycles) minus dim B_k(L). To find kernel relations, track dependencies of the concatenated columns [D_{k+1}(L), included generators]. Project dependencies onto the source generators; an independent nonzero projection gives a killed combination with a filling chain whose boundary equals that included cycle. Verify rank-nullity. `surviving_generator_indices` is a selected image basis, not every individually surviving source generator. Other source generators can have nonzero but dependent images. `kernel_generators` gives independent source combinations, not just individually killed cycles. Index lists are zero-based and refer to the order of the source `generators` in the same dimension.

## Exact affine geometry

For vertices v0,...,vn in R^n, signed simplex volume is det([v1-v0,...,vn-v0])/n!. Under x'=Ax+b it scales by det A. Output before/after squared lengths in lexicographic vertex-pair order (i,j), i<j. Degenerate simplices are admitted and reported as such. Translation has no effect on distances; invertibility or nonzero orientation is not isometry. Exact arithmetic avoids ambiguous epsilon thresholds but does not resolve uncertain physical coordinates.

## JSON interface

Use `python -B scripts/topology.py INPUT.json`, or JSON on stdin. Strict keys. `homology` fields: `facets` (0..128 lists, each 1..4 unique nonempty string vertex IDs; may contain nonmaximal/duplicate simplices; closure deduplicates them), total 512 faces. Empty list is the empty complex with unaugmented beta all zero. Results list dimensions 0..3, face counts, ranks, Betti numbers and generator pairs. `inclusion` fields: `source_facets`,`target_facets`; actual face inclusion is required. Results include source/target homology and `induced_map`. `affine` fields: `vertices` (n+1 rows of n coordinates, n=1..6), `linear_map` n by n and optional `translation` (default zero). Bounded exact rational entries; unknown fields, duplicate vertex within simplex, invalid inclusion and malformed coordinates fail closed (exit 2). JSON rationals use canonical strings on output. Python/SymPy.

## Examples and boundaries

`filled-cycle.json`: three edges give beta1=1; adjoining the 2-simplex makes beta1=0. The source cycle is exactly the boundary of [a,b,c]. The tetrahedron surface has beta=(1,0,1,0); filling the 3-simplex kills the H2 class. Connecting two isolated vertices kills one independent H0 combination, not both. A triangle edge graph and a filled triangle have the same one-skeleton; a graph current may persist despite the latter's zero H1. Choose the chain complex appropriate to the problem, not a desired answer.

`affine.json`: area 1 becomes signed area -6 under determinant -6, with squared edge lengths (4,1,5) becoming (16,10,34). These are exact mathematical properties, not a certificate of geometric reconstruction from noisy data. The finite proof and output witnesses do not establish arbitrary homeomorphism, integral homology, persistent barcodes, topology of a continuous sampled object or physical mechanisms.
