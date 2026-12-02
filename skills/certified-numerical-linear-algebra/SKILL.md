---
name: certified-numerical-linear-algebra
description: >-
  Construct rigorous matrix-computation certificates when residuals, ill-conditioning, scaling, preconditioning, uncertain coefficients or a target-specific error changes a scientific or engineering conclusion. Use for exact or interval linear systems, weighted-norm invertibility certificates, componentwise solution enclosures and primal-dual target error bounds. Distinguish the represented exact matrix family, approximate numerical computation, certified errors and measured system validity. Not ordinary matrix multiplication, generic performance tuning, arbitrary eigensolver certification, statistical confidence inference or proof that a physical system is safe.
---

# Certified Numerical Linear Algebra v1.0

Start with the matrix family, actual input precision, physical units, approximate solution and target functional. Separate model error, rounded input error and arithmetic execution error. A small residual is not a small solution error unless the inverse action is controlled. Prefer a direct exact solution for a routine small exact matrix.

- Construct a comparison matrix using an approximate left inverse R. For the declared entrywise family A=A0+Delta, |Delta|<=D, use M=|I-R A0|+|R|D. Look for a positive scaling s with M s<s. An unweighted row norm above one does not rule out a contraction in a weighted norm. Verify the inequality using exact rational data before asserting uniform invertibility. Failure of this sufficient certificate does not prove a singular family.
- For b=b0+d, |d|<=h and candidate x0, bound the fixed-point error by v=|R(b0-A0 x0)|+|R|(h+D|x0|). Obtain the nonnegative componentwise supersolution B=(I-M)^(-1)v. Retain the actual residual, M, scaling, B, and componentwise intervals. This certificate covers every matrix/right-hand side in the admitted rectangular family, even if extrema are not jointly attainable.
- When only c^T x matters, construct an approximate dual vector z. Use c^T(x-x0)=z^T(b0-A0 x0)+(c-A0^T z)^T(x-x0)+z^T(d-Delta x). Use the original shared uncertainty rather than unrelated extrema when a tighter bound requires it. Intersect the sound dual and direct intervals. Large component uncertainty need not imply large uncertainty in a specific target. Distinguish exact target identity from a bound.
- For large sparse matrices use the actual sparse operator and validated norm/error estimates, not a dense exact inverse as a mandatory step. Separate conditioning, backward error, convergence and implementation cost; prefer a sound approximate-inverse or residual certificate that preserves the required target.

Read [matrix certificate contract](references/linear-certificate-contract.md). Run `python -B scripts/linear_certificate.py examples/scaled-box.json` for small exact rational systems (SymPy). `target-dual.json` and `uncertified.json` provide positive and adverse cases. No automatic float-to-exact conversion, verified arbitrary floating-point execution, general spectral enclosure or guaranteed sharp interval hull is provided.

Use Computational Numerical Discovery for discovering nonlinear laws and root/range enclosures, Feedback Control Synthesis for controller construction, Signal & Inverse Operator Design for estimator design, Optimization & Duality Certificates for optimization proofs, and Metrology for a real measurement error budget. Return the exact certificate or scoped inability to certify, the target bound, and the assumption that matters most. Do not make verification a universal extra stage.
