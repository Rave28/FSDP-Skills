# Exact uncertain linear systems

Input JSON has `A` (square n by n, 1<=n<=12), `b`, `x` (length n nominal right-hand side and candidate); optional nonnegative entrywise `A_radius` and `b_radius` default to zero, approximate inverse `R` defaults to the exact nominal inverse when nonsingular, positive `scale`, `target` c and optional `dual` z. Entries are integer JSON numbers or exact decimal/fraction strings, not floating JSON numbers. The helper rejects unknown fields, repeated JSON keys, nonfinite data and files above 1 MB. Only Python and SymPy are needed. Run from the package directory, or provide absolute paths.

## Proof and interpretation

For any admitted A,b, |I-R A|<=M and |R(b-A x0)|<=v. If s>0 and gamma=max_i (M s)_i/s_i<1 then I-R A is contractive in the weighted sup norm. R A and thus A are nonsingular. The exact solution error e satisfies e=R(b-A x0)+(I-R A)e. Neumann series and entrywise comparison imply |e|<=B=sum_{k>=0} M^k v=(I-M)^(-1)v. A certificate B>=0 satisfying B=v+M B is directly checkable. If no s is supplied, try ones, then solve (I-M)s=1 and require positivity and strict contraction. This is a search for a sufficient comparison certificate, not an exact interval-matrix regularity algorithm. All emitted quantities are rational; `weighted_norm` is for the comparison bound, not a general matrix condition number.

For the target, the direct interval is c^T x0 +/- |c|^T B. The dual interval is centered at c^T x0+z^T(b0-A0 x0) with radius |c-A0^T z|^T B+|z|^T[h+D(|x0|+B)]. Both include all admitted solutions. Intersect them. They are outer intervals, not generally attained endpoints. If z is omitted use R^T c. Uncertain parameters sharing a more restricted support than the rectangular family are conservatively enclosed; do not invent independence probabilities.

## Examples

- `scaled-box.json`: comparison M has first row sum 2.01; a positive scaling proves gamma=22099/29900<1. The direct target radius 41208/7801 is tightened to 25606/7801 by the supplied default dual construction.
- `target-dual.json`: direct target interval [-2,2], dual interval [0,0] for identity matrix and b=(1,1), target x1-x2.
- `uncertified.json`: admitted family includes a singular matrix; helper returns NOT_CERTIFIED (which does not, in general, prove singularity).

No physical measurement admission or generic numerical performance guarantee follows. The core mathematical basis is the weighted induced-norm contraction, matrix Neumann series and adjoint residual identity, with complete derivation above.
