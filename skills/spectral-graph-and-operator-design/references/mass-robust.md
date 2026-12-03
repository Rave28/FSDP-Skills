# Robust generalized spectral threshold under positive node masses

## Model

For a fixed scenario, M=diag(m_i)>0 and L is the same symmetric positive-weight graph Laplacian model as the original helper. The continuous dynamics M xdot=-Lx conserve 1^T M x; relevant energy is ||x-mean_M(x)1||_M^2. Each scenario is a complete fixed positive mass vector; one common chosen offered edge augmentation must meet the threshold in all scenarios. Do not take coordinatewise extremes or average masses in place of the declared set. This is not an analysis of time-varying masses, directed dynamics, or arbitrary capacity objectives.

For Q=[e_i-(m_i/m_last)e_last] spanning weighted-mean-zero states, gap >=g exactly iff A=Q^T(L-gM)Q is PSD. The original exact Schur-congruence certificate yields nonnegative pivots or a negative vector v. Lift x=Qv; x^T L x/(x^T M x)<g certifies failure, and 1^T M x=0. If A is PSD singular, take a nonzero null vector v; Lx-gMx is orthogonal to the weighted-mean-zero space, hence is proportional to M1. It has zero sum, so that proportionality is zero; the certificate is an exact generalized eigenvector at the gap. On success the weighted centered norm decays at least exp(-g t), its squared value at exp(-2g t). These claims are for constant masses and the declared symmetric continuous dynamics, not measured settling or arbitrary time discretization.

Enumerate edge subsets by cardinality up to the offered budget. For each subset check all full mass scenarios, retain a witness against each rejected subset and every winner of the first successful cardinality. No inference outside the finite menu. Run `python -B scripts/mass_robust.py examples/mass-robust.json`: one edge of weight 1 has gap 2 for masses (1,1), but 1 for (2,2); the second parallel weight-1 increment gives gaps 4 and 2, so one shared increment is necessary and sufficient for g=2.

## Contract

`n`: 2..12; `edges`: <=66 [i,j,w] with distinct valid indices and positive rational weight; `masses`: 1..8 full strictly positive exact vectors; `threshold`: nonnegative rational; `increments`: <=8 offered positive edges; optional `budget` 0..len(increments). Parallel weights add; rational JSON contract uses original exact_io. Output baseline per scenario, minimizing sets, per-scenario certificates, rejected-set first failing scenario and weighted witness. Tests use independent principal minors on the restricted form and exact small enumeration. Established generalized Rayleigh analysis applied to a robust finite design; no field performance or model-advantage claim.
