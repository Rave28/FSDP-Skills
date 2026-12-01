# Finite first-order locality and bounded exact games

## 1. Connectivity is not first-order definable even on finite simple graphs

Fix quantifier rank q>=0. Let L=(q+1)(2^{q+1}+1)+1 (increase to 3 if necessary). Compare A=C_{2L}, one cycle, to B=C_L disjoint union C_L. Both finite, with 2L vertices. A is connected and B disconnected. Choose a cyclic orientation of each component for the proof; orientation is not part of the undirected signature. Let delta(u,v) mean a signed offset k along the chosen cyclic successor when |k|<=2^r, for an indicated r; otherwise label it FAR. Components have length >2^{q+1}, so this short offset is unique. Points in different components are FAR.

Invariant after any paired pebbles with r rounds remaining: for every ordered pair of selected points, the short signed offsets up to 2^r agree, or both are FAR. Initially vacuous. For a Spoiler move x with r>=1, put t=2^{r-1}. If x is within signed offset k, |k|<=t, of an old point a, respond with the same shift from the paired point a'. Any other old point b that is within t of x has a short signed offset from a of magnitude <=2t=2^r; by the old invariant it has the same offset in the other structure, hence the same offset from x'. Conversely if a point b' is within t of x', the old invariant supplies the corresponding offset back to b. For all other pairs both are FAR at threshold t. If x is far from every old point at threshold t, choose a point outside all the balls of radius t around paired points in the other structure. At most q(2t+1)<=q(2^q+1) vertices are excluded, less than 2L. This construction works in either direction. Old pair relations remain valid at the smaller threshold. Repeated selections are handled by offset zero.

At r=0, offsets 0 and +/-1 preserve equality and undirected adjacency, so the selected mapping is a partial isomorphism. Duplicator wins the q-round game. By the Ehrenfeucht-Fraisse theorem the two structures satisfy the same first-order sentences of quantifier rank <=q in the graph signature (equality plus adjacency). Since every sentence has finite rank and connectivity differs, no such sentence defines connectedness on all finite simple graphs. This is an arbitrary-rank proof; the bounded script is not the source of that theorem. The construction can also handle one directed successor relation by preserving signed +1, but not automatically richer signatures.

## 2. Exact bounded game with a negative control

For small simple graphs, a recursive game oracle first checks equality and adjacency for all already matched positions. For r>0 it requires that each possible move in A has at least one matching response in B with r-1 remaining, AND each move in B has a corresponding response in A. At r=0 a partial isomorphism suffices. This is exact on the specified game, not a heuristic.

C12 versus C6+C6 has a Duplicator win at rank 2 and 3 in the local exhaustive game. C3+C3 versus C6 ties at rank 2 but differs at rank 3 (existence of three distinct pairwise adjacent vertices). A naive negative control C3 versus C4 already differs at rank 2 because C4 has distinct nonadjacent vertices and C3 has none. This correction matters: isolate the intended expressive depth rather than conflating triangle existence with a lower-rank feature.

The helper permits empty graphs as a combinatorial game boundary; standard first-order semantics normally require nonempty structures. Interpret those boundary tests as game semantics only. The tool is deliberately restricted to <=16 vertices per side and rank<=3. `locality_sizes(q)` gives the large witness sizes (does not build or search them); the general proof is the signed-offset invariant above. No global validity, compactness algorithm, or proof-assistant acceptance is inferred.

## 3. Transfer boundary

A compactness argument for unrestricted structures does not by itself settle finite-only definability. The finite-cycle construction does. If a new signature includes transitive closure, connectivity can be definable; if it includes a linear order, the specific cyclic-offset strategy need not preserve that order. Re-establish the model class and language before using the obstruction.
