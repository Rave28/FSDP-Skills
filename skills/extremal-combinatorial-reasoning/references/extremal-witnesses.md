# Profile and structural extremal witnesses

## 1. Exact profile feasibility beats a fractional bound

Let F be an antichain of subsets of [n] supported only on levels 1 and k, 2<=k<=n. Suppose F contains a distinct singletons and b distinct k-sets. Write S for the selected singleton elements. No k-set may contain any element of S, since that singleton would be a proper subset. Conversely, any k-sets from the complement of S are mutually incomparable and incomparable with the singletons. Thus

0<=a<=n, 0<=b<=binom(n-a,k),

with binom(m,k)=0 when m<k, is necessary and sufficient (for integer a,b). Upper-bound equality holds exactly when all k-subsets of the complement occur; any admissible b can be realized by a subfamily. This is a shadow argument, not a general two-level profile characterization for arbitrary smaller rank.

The LYM bound, obtained by counting disjoint events of a uniformly random maximal chain hitting a member, is a/n+b/binom(n,k)<=1. Necessary for all antichains, not sufficient for a prescribed integer profile. For n=4,a=3,k=3,b=1 its left-hand side is 3/4+1/4=1, yet the complement has size 1 and b must be zero. This gives a precise negative transfer from fractional aggregate relaxation to discrete existence. For n=8,a=2,k=3 the sharp b is 20, attained by all triples on six remaining elements. For multi-level or rank>1 lower-level families, compute the actual shared upper shadow; cardinalities alone may not determine it. Kruskal-Katona-type tools apply only under their exact shadow orientation and assumptions.

## 2. Classify pairwise-intersecting edges, not merely their size

For distinct 2-subsets of [n], n>=2, suppose every two edges meet. If all edges share a vertex they are a star subfamily, size<=n-1 (including empty/singleton families). Otherwise pick two distinct edges {a,b},{a,c}. A third edge not containing a must be {b,c} to intersect both. An additional edge intersecting all three must be one of these three: an edge containing a needs b or c, and one not containing a must contain b and c. Thus the family is exactly a triangle. For n>=3, the sharp maximum is max(n-1,3); n=2 gives 1. Both constructions show attainment as appropriate. For n=4 both a triangle and a full star attain 3; for n>=5 any size>3 is necessarily a star subfamily. That last structural threshold is stronger than just a maximum; no general k-uniform stability theorem is asserted.

## 3. Helper

`profile(n,a,k)` produces the upper bound and canonical attaining family for the singleton/k-level case (cap n<=30, at most 100000 explicit k-sets; use formula beyond). `intersecting_edges(n,family)` checks distinct valid edges, returns a disjoint witness or classifies a star/triangle and the sharp global bound. The proof, not a small-family enumeration, covers all valid n. Do not apply the triangle/star classification to hyperedges with k>2 or families that need not be pairwise intersecting.
