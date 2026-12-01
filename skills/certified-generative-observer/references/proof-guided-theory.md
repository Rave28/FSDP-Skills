# From failed proof steps to reusable lemmas

## Construction pattern

Find the actual unclosed obligation, not a generic suggestion to strengthen induction. Compare the recursive call's argument/context with the one allowed by the induction hypothesis. Preserve quantifiers; abstract the changing argument only when the stronger statement has a plausible base and step. Test short instances and attempt an algebraic counterexample. If the strengthening fails, identify whether the domain, recurrence, missing equation or desired statement is at fault. Do not promote testing to theorem proving. Extract a lemma whose proof is reusable and whose specialization gives the original goal. For each further consequence, provide the explicit reasoning back to original semantics; a useful theorem is enough if no second consequence follows.

## Structural recursion: accumulator generalization

Let rev([])=[], rev(x::xs)=rev(xs)++[x]; let R([],a)=a and R(x::xs,a)=R(xs,x::a), with ++ associative list concatenation and [] its identity. The goal R(xs,[])=rev(xs) has a naive structural-induction obstruction: the recursive call has accumulator [x], not []. Generalize only the accumulator to prove

    R(xs,a)=rev(xs)++a   for all finite lists xs,a.

Base is identity. Step: R(x::xs,a)=R(xs,x::a)=rev(xs)++([x]++a)=(rev(xs)++[x])++a=rev(x::xs)++a. The original follows at a=[]. This is an actual proof, not an inferred law from sampled lists.

A second operational lemma, R(xs++ys,a)=R(ys,R(xs,a)), follows by induction on xs using the recursive definition. Combining both gives rev(xs++ys)=rev(ys)++rev(xs). The latter yields rev(rev(xs))=xs by induction on xs. The consequences address accumulator correctness, composition of processing segments, and inversion. Do not claim all follow from the first lemma alone without the composition proof. The proof is an illustrative classical pattern, not scientific priority. Lists, concatenation and induction are outside the affine helper.

## Affine proof family: common missing relation

Take state (n,s,t,d), start (0,0,0,1), and total maps indexed by k in {1,3}:

    n'=n+k
    s'=s+k*d+k*(k-1)
    t'=t+k*d+k*(k-2)
    d'=d+2*k.

Goals p=s-n^2=0 and r=t-n^2+n=0. With only p=r=0, the step is not valid for arbitrary d. Their pullbacks are p'=p+k*q and r'=r+k*q, where q=d-2*n-1. The new relation q'=q. The tool extracts a basis p,r,p+q from the original goals and their pullbacks; subtract p to obtain q. The base p=r=q=0 holds, and these three equations give a joint induction proof. The backward closure dimension is 3 vs target rank 2; any pullback-invariant linear polynomial span containing p and r must contain q since k=1 is allowed. If the initial state is changed to (0,0,0,2), both original equations hold at time zero but fail at the first jump_1: (1,2,1,4), p=r=1. This is a concrete witness, not merely an induction failure.

The shared relation supplies genuinely different uses:
1. **Correctness for arbitrary jump size:** algebraic substitution gives the same three pullback relations for every real k, not only {1,3}. So the proof generalizes to any permitted integer jump, with no numerical sampling. This is a direct derivation extending the input class, not a helper certificate for the expanded alphabet. For nonnegative integer jumps, the resulting state depends only on the total length N, and equals (N,N^2,N(N-1),2N+1). This supports replacing many increments by one exact jump in the mathematical recurrence.
2. **Observation/consistency:** eliminate n: n=s-t, d=2(s-t)+1, and s=(s-t)^2. In particular, when n is not stored, the pair (s,t) determines n and the next increment d on admitted states. If t and d are observed, the discovered equality d^2-4d-4t+3=0 supplies a necessary consistency check without access to n or s. These are deterministic relations for this recurrence; observing a zero residual is not independent proof of hardware correctness. They cannot detect every coordinated error.
3. **Exact reachable set for the stated alphabet:** necessity follows from the three equations and n being a nonnegative integer; sufficiency follows by taking n copies of jump_1. Without the nonnegative integer constraint, the real algebraic solution set contains spurious states. Do not confuse equality discovery with reachability.

The degree-2 monomial basis has 15 terms. Since n can be any nonnegative integer and all features are polynomials of degree <=4 in n, the reachable feature span has dimension 5 (features include 1,n,n^2,ns,s^2). Thus 10 linearly independent degree-2-or-less equalities exist; the tool returns 7 extra directions beyond the 3-dimensional target closure. This rank result is useful for explaining the size of the relation family, not evidence of seven logically independent new laws. The most valuable output is the shared q and the constructive consequences, not the number of generated formulas.

## Boundary and routing

Use constraint-guided-constructive-synthesis for generating a formula/program from a specification; use computational-numerical-discovery for data-driven laws and numerical obstructions. Here start from related theorem goals and a specific reusable missing proof concept. Use direct algebra or structural induction when it suffices, without invoking a helper. For proof assistant verification supply exact intended theorem and bridge; do not imply Lean/Isabelle was run. Respect original guards, domains and all protected studies. If proof cannot close, return a smaller proved lemma or explicit obstruction, not a forced successful family.
