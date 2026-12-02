# Ordered reversible protocols: attainable spectral circulation

## Domain and operation

Two labeled three-state continuous-time Markov stages; row-vector convention; initial distribution and common invariant law pi=(1,1,1)/3. Real symmetric graph Laplacians L_i have exact zero row sums and nonpositive off-diagonal entries; -L_i is the generator. Durations t_i>0. Disconnected stages allowed. If a strictly irreducible stage is required, require its smaller nonzero-plane eigenvalue a_i>0. Do not impose any hidden apparatus thermodynamics, arbitrary nonuniform equilibrium, extra stages/states, or infer rates from endpoint data. The exact theorem is model-conditioned, not field evidence.

Use P_i=exp(-t_i L_i), forward M=P_1 P_2, reverse R=P_2 P_1=M^T. C=(M-M^T)/3 is endpoint pair probability current **per cycle**; skew and zero divergence imply C12=C23=C31. Microscopic integrated net edge currents are zero because the initial common equilibrium remains invariant through both stages and each jump flux balances its reverse. The forward/reversed-protocol endpoint joint laws M_ij/3 and R_ji/3 coincide; their KL is exactly zero. Same-order swapped endpoint KL compares M_ij/3 against M_ji/3, a different statistic. It can be positive or infinite. This is not a thermodynamic work estimate for the switching controller or apparatus.

## Sharp constrained construction

Write J=11^T/3, e=(1,-1,0)/sqrt(2), w=(1,1,-2)/sqrt(6), v(theta)=cos(theta)e+sin(theta)w. With mean-zero-plane eigenvalues 0<=a<=b, L=a(I-J)+(b-a)vv^T. Its transition is J+exp(-at)(I-J)-g vv^T, g=exp(-at)-exp(-bt). Isotropic a=b gives g=0 regardless of axis.

The product commutator is g1*g2*(v1^T v2)*(v1 v2^T-v2 v1^T). Its restriction to the plane has skew norm g1*g2*abs(sin(2(theta2-theta1)))/2. For a 3-state zero-row-sum skew matrix with common oriented off-diagonal c the norm is sqrt(3)*abs(c). Thus |C12|=g1*g2*abs(sin(2(theta2-theta1)))/(6sqrt(3)).

This is not enough to optimize: a spectral rotation must be a genuine rate matrix. By permutation/sign symmetry reduce the axis to theta in [0,pi/6]. Only v2*v3 can be positive, equal to [2cos(pi/3-2theta)-1]/6. Nonpositive off-diagonals require (b-a)*v2*v3<=a/3. Consequently allowed unoriented axes modulo pi form intervals centered at k*pi/3 (k=0,1,2), half-width

- delta=pi/6 if b<=3a (also isotropic);
- delta=[pi/3-acos((b+a)/(2(b-a)))]/2 otherwise, including delta=0 when a=0<b.

Relative angles therefore have the same centers and half-width D=delta1+delta2. The closest ideal maximum pi/4 lies pi/12 from pi/3. The maximum factor m(D)=1 if D>=pi/12; otherwise sin(2(pi/3-D)). In the restricted case the nearest same-center angle has a smaller factor. The **sharp fixed-duration maximum** is g1*g2*m(D)/(6sqrt(3)). For D<pi/12 choose theta1=delta1, theta2=pi/3-delta2. Otherwise x=min(delta1,pi/12), y=pi/12-x, choose theta1=x, theta2=pi/3-y. These satisfy both generators' rate constraints and attain the bound. Orientation sign can be reflected or protocol order reversed to change the signed current. For identical positive anisotropic spectra the ideal angle is reachable iff b/a<=3+2sqrt(2). For a1=a2=0 with positive b's the bound reduces to g1*g2/12.

The exact formulas establish continuous optimality in this model. The helper returns numerical generators and checks eigenvalues, positivity, matrix exponentials and achieved current. Small signed roundoff in rates at active constraints is explicitly clipped within normalized machine precision, not an exact algebraic certificate for printed decimals. A tiny computed residual is not a rigorous interval bound.

## Timing targets

For independent durations and a>0,b>a, g(t) has unique maximum at log(b/a)/(b-a), found by differentiation. If a=0<b, the supremum g=1 is only approached as t->infinity; with both a=0 the nonzero current supremum is 1/12. If either stage is isotropic the current is zero for every positive duration. For fixed total T, strict concavity of log g(t) for anisotropic stages gives equal split for identical spectra and a unique interior root of equality of logarithmic derivatives for unequal spectra. The root is numerical in the helper. Fixed-duration per-time value is per-cycle value/(t1+t2); a free-cycle optimum is NOT a free per-time optimum. With fixed T the ranking is equivalent but free-time rate optimization is not implemented. Do not silently use the free-cycle result for a per-time target.

## Exact counterexample and graph support

For edge 1-2 followed by edge 2-3 use exchange probabilities h,k in (0,1/2), corresponding to positive b_i*t_i=-log(1-2h_i). Row transitions are [[1-h,h,0],[h,1-h,0],[0,0,1]] and [[1,0,0],[0,1-k,k],[0,k,1-k]]. Then M13=hk>0, M31=0, C13=hk/3. At h=k=1/4 this is 1/48. R=M^T; same-order KL infinite, reversed-protocol KL zero, model microscopic jump entropy production zero, apparatus dissipation not inferred. For arbitrary admitted rates and positive durations a stage transition has positive support exactly on its connected components (including diagonal); multiply the two Boolean reachability matrices for endpoint support. Do not threshold near-zero numerical probabilities into exact zeros. If exact support is asymmetric, same-order KL is infinite even if numerical expm loses a tiny entry; if symmetric support has a numerically nonpositive computed probability, report finite-statistic numerical evaluation unresolved. No artificial epsilon smoothing of the KL.

## Tool contract

Python 3 with NumPy and SciPy; no external network, data or apparatus access. Run `python -B scripts/protocol_reversal.py INPUT.json` (or JSON on stdin). JSON object with exactly the fields of its mode; numbers or rational strings are allowed. Reject booleans, nonfinite values, unsorted/negative spectra, nonpositive durations, wrong shape, changed-law/model fields and unsupported targets. For `evaluate`, supplied Laplacians must have exact rational row sums, symmetry and off-diagonal signs (use rational strings for exact fractions). Use edge rates in `witnesses` as the authoritative numerical realization; rounded displayed Laplacians need not have exact decimal row sums.

| mode | additional fields | result |
|---|---|---|
| fixed | spectra:[[a1,b1],[a2,b2]], durations:[t1,t2] | sharp numerical value of analytic bound, witness, matrix/current checks, endpoint KL distinction |
| free_cycle | spectra | finite maximizers or explicitly nonattained limit; no per-time optimum |
| fixed_total | spectra, total_duration | optimal positive split by log-gap concavity and numerical root, then fixed-duration witness |
| evaluate | laplacians:[L1,L2], durations:[t1,t2] | admissible supplied protocol, transition/current/reversal analysis; no optimum |
| one_edge | exchange_probabilities:[h,k] | exact rational matrices and support/current certificate, valid realization via rate-duration relation |

Floating-point envelope: require finite representable inputs, no collapse of distinct spectra, positive a/b>=1e-12 for nonzero a, rate-duration products within 1e4 for numerical exponentials/spectral gaps, representable split and witness rates. These are implementation limitations, not theorem restrictions. Numerical checks use 2e-10 absolute matrix/current tolerance and normalized spectrum residual. If bound is below absolute check tolerance, mark numerical resolution accordingly. Matrices and finite KL are ordinary floating point, not rigorous interval estimates. Exact zero/infinity classifications use model identity or support logic, not float thresholds. JSON null on infinite KL means infinity as indicated by its status, not zero; null duration in free-cycle result denotes infinite-time limit. Reject numerical failures with exit 2 and explicit reason, not a claim of mathematical infeasibility. For outside-envelope rates use higher-precision/model-specific direct reasoning. For noisy measured endpoint laws or hidden nonreversible mechanisms use a distinct inferential analysis.

## Source and preservation

FSDP-STOCHASTIC-APPARENT-CIRCULATION-001, 2026-11-29; handoff `L1/next_source/PROTOCOL_REVERSAL_SOURCE_NOTE.md`, derived from full rendered source report `file_00000000d3248210a4bf0f9412c388e2` v1. Checker `file_00000000706c82108bb749a9e3e54947` and RUN.log `file_00000000d35c8210a74a645a601cf042` survive as labelled transcription/reported data; raw original bytes not recovered. Transfer implements the existing theorem with fresh tests, not a new source-study rerun or novelty claim. Keep source proof, exact rational examples and numerical tests distinct; no causal model-improvement claim. Scenario & Oracle Engineering owns fault/oracle coverage; Scientific Experiment Architect owns a new discriminating physical experiment; use them only for distinct tasks. This module complements, does not replace, thermal inventory ordering and passive-network design.
