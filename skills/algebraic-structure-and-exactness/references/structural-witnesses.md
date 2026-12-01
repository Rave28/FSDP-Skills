# Structural lifting and exactness witnesses

## 1. Same underlying dimensions, different equivariant splitting

Let k be a field; let the cyclic group C_n act on k^n by cyclic permutation of standard basis vectors. Augmentation epsilon(x)=sum x_i is onto the trivial representation k. Its kernel W has dimension n-1 and is invariant. The exact sequence 0 -> W -> k^n -> k -> 0 splits as vector spaces. Does it split as C_n-representations?

An equivariant section s:k->k^n is determined by v=s(1). Equivariance forces v=(c,...,c), since the group cyclically permutes all n coordinates. The section equation is epsilon(v)=nc=1. It has a solution iff n is nonzero/invertible in k. In characteristic zero the solution is c=1/n; in characteristic p>0 it exists iff p does not divide n. This is a complete constructive criterion for this sequence. Over F2 with n=2, the invariant line is span(1,1), which is itself W, so no invariant complement exists. Over Q or F3 it splits. The same two dimensions are not a splitting certificate. For a different representation with trivial action, any vector-space split is equivariant even if p divides the order of the group. Therefore do not generalize nonsplitting from failed averaging.

Universal-property aspect: a linear map f:V->Y descends to V/W iff f(w)=0 for all w in W. The descended map is unique since the quotient map is onto; if the original f is equivariant and W invariant, the descended map is equivariant. An arbitrary vector-space section of the quotient does not guarantee that property.

## 2. Base change of an exact-at-degree-one complex

Take C_1=Z, C_0=Z and boundary d=n (n>=1), all other groups zero. H_1=0, H_0=Z/n. Tensor over Z with Z/m, m>=2. The new differential is multiplication by n on Z/m. Set g=gcd(n,m). Its kernel consists of multiples of m/g modulo m, a cyclic group of order g; its image consists of multiples of g modulo m, and the cokernel is Z/g. Proof: n x=0 mod m iff m/g divides x; the image equality follows from Bezout's identity. Thus H_1'=Z/g, H_0'=Z/g (Z/1 denotes zero). At n=m=2 the differential vanishes and a new nonzero H_1 appears; at n=2,m=3 the differential is invertible. Do not replace tensor by rational rank calculation: tensoring with Z/m is not generally exact. The H_1' is the Tor_1^Z(Z/n,Z/m) in this explicit free resolution; this computation does not prove the general universal coefficient theorem.

## 3. Exact helper

`cyclic_section(n,p)` requires n positive integer and p=0 (Q representative) or prime p; returns the coefficient c or None if this particular sequence has no section. `tensor_cyclic(n,m)` returns orders of H_1/H_0, generator of kernel and generator of image modulo m. It neither handles arbitrary chain complexes nor decides representation equivalence. Extend with actual matrix/module algorithms and ring assumptions when needed. Independently check section equations, kernel and image inclusion and equality, and induced-map well-definedness.
