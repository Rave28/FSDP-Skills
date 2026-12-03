# Quantum contracts and derivations

Use exact integers or rational strings; a complex entry is [real,imag] using that representation. No evaluated symbolic input is accepted. Matrices use computational basis ordering, with output index varying fastest in the Choi matrix. SymPy provides exact rational and quadratic radical arithmetic. Dimensions are capped: input_dim*output_dim<=8 for explicit Choi/PPT, at most 32 Kraus matrices. `transpose_mix` uses an analytic expression for d<=32. Outputs express exact numbers as strings, not floating-point claims.

## Channel

The unnormalized Choi matrix J=sum_ij |i><j| tensor Phi(|i><j|) is positive semidefinite iff the linear map is completely positive. Partial trace over output must equal I_input for trace preservation. For Kraus input J=sum_k vec(K_k)vec(K_k)^dagger with column-stacked vectors; the partial trace is transpose(sum K^dagger K). All principal minors nonnegative characterize Hermitian PSD (strictly positive leading minors characterize PD only). A negative principal determinant is an exact rejection certificate, not an eigenvector. A non-Hermitian matrix fails before testing minors. No arbitrary code or symbolic expressions are parsed.

## Transpose mixture

Phi_p(X)=p X^T+(1-p) Tr(X) I/d, 0<=p<=1. It preserves positivity of individual states and trace. Its Choi matrix is p F+(1-p) I/d, where F swaps tensor factors. F has eigenvalues +/-1 on symmetric/antisymmetric subspaces. Thus the sharp CP threshold is p<=1/(d+1). At equality the Choi matrix is 2/(d+1) times the symmetric projector. Kraus operators sqrt(2/(d+1)) E_ii and (E_ij+E_ji)/sqrt(d+1) for i<j sum K^dagger K=I and yield (Tr(X)I+X^T)/(d+1). Mix this channel with the depolarizer with weights p(d+1) and 1-p(d+1). Above threshold an antisymmetric unit vector witnesses negativity. The normalized Choi eigenvalues divide by d; do not confuse conventions.

## PPT

For rho on A tensor B, transpose B indices only. For a separable product mixture each term remains PSD, so a negative partial-transpose minor proves entanglement. Return PPT_ONLY if none. The helper intentionally makes no broad separability claim (PPT suffices in 2x2 and 2x3 by a separate theorem).

## Minimum-error discrimination

For known qubit states rho0,rho1 and p=prior0, let D=p rho0-(1-p)rho1. Success for E0 is (1-p)+Tr(E0 D). For 0<=E0<=I the maximum occurs on the positive eigenspace, with value (1+||D||_1)/2. In dimension 2, use the exact quadratic eigenvalues l+,l-. If both nonnegative, choose I; if both nonpositive, choose 0; otherwise E0=(D-l_minus*I)/(l_plus-l_minus). E1=I-E0. Check the exact success identity. This is the Helstrom bound for the stated one-copy average-error task, not unambiguous discrimination or an arbitrary restricted measurement problem.

## Foundations

Classical mathematical results used here: Choi's complete-positivity theorem, Kraus operator representation, Peres partial-transpose criterion, Helstrom minimum-error discrimination, and Knill-Laflamme exact error-correction conditions. The formulas and witness checks above make the actual local helper contract self-contained. No claim of research novelty, physical implementation, or model uplift follows.
