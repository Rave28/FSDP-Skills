# Target stability beyond finite rank

## 1. General real Hilbert-space theorem

Let T:H->K be bounded linear between real Hilbert spaces, and let L(x)=<g,x> with g in H. There exists finite C such that |L(x)|<=C||Tx|| for all x iff g belongs to ran T* (not merely its closure).

Sufficiency: if T*h=g, then L(x)=<h,Tx>, so C=||h|| works. Necessity: the inequality forces L to vanish on ker T; define l(Tx)=L(x), well-defined and bounded on ran T. Extend by continuity to closure(ran T), a Hilbert subspace; Riesz gives h in this closure with l(y)=<h,y>. Hence T*h=g. The least constant is ||h||, since ran T is dense in its closure and the norm of l is ||h||. Any other representer differs by an element of ker T*=closure(ran T)^perp, so this h has minimum norm. Exact identifiability only needs g perpendicular to ker T, equivalent to g in closure(ran T*); the actual range requirement is strictly stronger in general. The proof uses a real inner-product convention; adapt conjugation for complex spaces.

## 2. Concrete compact injective operator and sharp threshold

On real l2 define (Tx)_n=x_n/n for n>=1. T is bounded, injective, and compact because finite truncations converge to T in operator norm with error 1/(N+1). Its range contains finite-support sequences, so is dense. The vector y_n=1/n lies in l2 but not in ran T (preimage would be all ones), so the range is not closed and inversion is unbounded (||Te_n||=1/n).

Let g_n=n^{-alpha} with alpha>1/2, so g in l2. Exact target identifiability holds by injectivity. The unique representer would be h_n=n g_n=n^{1-alpha}. Hence stability holds iff sum_n n^{2-2alpha}<infinity, i.e. alpha>3/2. For alpha=1 the target is well-defined but unstable. For alpha=2 the sharp constant is sqrt(sum 1/n^2)=pi/sqrt(6).

Finite truncation to N: C_N^2=sum_{n=1}^N (g_n/s_n)^2, s_n=1/n. Cauchy-Schwarz proves the bound; choose x_n=g_n/s_n^2 for n<=N (zero outside) to attain it when target nonzero. In alpha=1, C_N^2=N; in alpha=2, C_N^2=sum 1/n^2 <=pi^2/6. Every finite truncation is stable, but the first constants diverge. This is the target-specific obstruction, not a numerical precision issue. In the zero-target case the sharp constant is zero.

## 3. Helper contract

`finite_certificate(s,g)` accepts nonempty equal-length real exact rational sequences (integers, Fraction or rational strings; use these, not rounded floats). s may have zeros. If any zero coordinate has nonzero target coefficient, return an invisible basis vector and NONIDENTIFIABLE. Otherwise return representer h_i=g_i/s_i (0 where s_i=0), a finite sharp squared bound and saturating direction x_i=h_i/s_i (0 where s_i=0). The all-zero target has bound zero and zero witness, which verifies equality without nonzero amplification. The tool does not infer infinite convergence or certify a measured instrument.

## 4. Formal-certificate handoff

For s=g=(1,1/2) in R^2, the sharp squared bound is 2. The exact polynomial residual is 2(x1^2+x2^2/4)-(x1+x2/2)^2=(x1-x2/2)^2. A finite polynomial identity can be checked with Algebraic Proof Certificates under the declared real premises. (x1,x2)=(1,2) is a nonzero saturating witness. This does not prove the general infinite-dimensional theorem without the Hilbert-space argument above, and a local checker is not a Lean kernel.
