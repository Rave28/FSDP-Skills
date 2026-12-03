# Finite stochastic thermodynamics contract

## Stationary finite process

Given positive pi summing to one, require pi P=pi or pi Q=0. P row-stochastic; Q row-sum zero, nonnegative off-diagonal. Let F_ij=pi_i P_ij or pi_i Q_ij for i!=j (zero diagonal in rate case). Stationarity implies sum_j(F_ij-F_ji)=0. Keep positive arcs of the net current. Follow positive arcs until a cycle closes; subtract its minimum residual current. This removes at least one arc, preserves nonnegative circulation, and terminates. Sum weighted cycles exactly to reconstruct positive currents. The result is one decomposition, not uniquely identified cycles.

Compare stationary pair law with its transpose (equal total mass, including the rate case): sigma=sum_i,j F_ij log(F_ij/F_ji)=sum_{i<j} J_ij log(F_ij/F_ji). Nonzero finite terms combine positive weights and ratios >1. Infinite if forward-positive reverse-zero; zero iff detailed balance. Each cycle's affinity is log(product of ratios), and weighted affinity sum gives sigma (extended nonnegative arithmetic for infinite support). This is nats per step or nats per declared time unit. Physical interpretation as entropy production uses the admitted stationary identity-involution Markov path comparison, time-even state semantics and, for heat/work, independently valid thermodynamic assumptions. No apparatus dissipation is inferred.

A partition aggregates F by group pair. Log-sum gives the aggregated transpose-divergence <= fine divergence even with zeros. It measures only stationary edge-pair asymmetry, not necessarily coarse path entropy rate or a Markov model. In particular any two-group stationary aggregate has equal cross-group fluxes by conservation; positive hidden circulation can be completely missed.

## Ordered path reversal

Let p_{t+1}=p_t P_t, forward path law f(x_0,...,x_T)=p_0(x_0) product_t P_t(x_t,x_{t+1}). Supplied reverse kernels Q_t act from time t+1 to t; reverse starts p_T and executes Q_{T-1},...,Q_0. Viewed in forward coordinates r=p_T(x_T) product_t Q_t(x_{t+1},x_t). On f-positive paths every p_t at the realized state is positive. The factors p_t/p_{t+1} telescope, hence

D(f||r)=sum_t D(diag(p_t)P_t || (diag(p_{t+1})Q_t)^T).

This identity does not assume that the actual reverse marginal at each intermediate time equals p_{t+1}; those distributions in the summands are forward marginals. If any summand has support failure then a positive forward path has zero reverse mass, giving infinity. Each summand is a nonnegative KL of normalized adjacent-pair laws. Marginalization to endpoints gives D(p_0 M || (p_T R)^T), where M=P_0...P_{T-1} and R=Q_{T-1}...Q_0 (matrix notation uses diagonal marginals). Endpoint KL <= path KL by data processing. The same-forward swapped endpoint statistic is instead D(diag(p_0)M || (diag(p_0)M)^T). Neither defines physical heat without further premises.

## JSON

`stationary`: fields `mode`, `kind` ("discrete" or "continuous"), `operator`, `stationary`, optional `groups` (one string label per state). 1..12 states. Supplied stationary law must be strictly positive; reducible models admitted if this law is valid. `protocol`: `mode`, `initial` (nonnegative probability vector, zeros admitted), `forward_stages`, `reverse_kernels_by_forward_stage`; 1..12 matched stages, 1..12 states. Reverse kernels are indexed by forward stage, not reverse execution order. Identity state reversal assumed. Unknown keys, invalid shapes, nonstationarity, negative probabilities, invalid generators and nonfinite inputs are rejected. All probability and flux arithmetic rational. `terms` lists exact weight and ratio for sums of weight*log(ratio), combined by equal ratios; `value_nats_approx` is ordinary floating point, possibly null if unsupported or a positive exact status cannot be resolved as a positive numerical value, not an interval. Near equality it can lose resolution; exact status derives from support/equality and KL theory, never a tolerance. `INFINITE` has null approximate value. CLI input cap 1 MB, bounded rational entries, exit 2 on invalid/unsupported input.

## Cases

`stationary-cycle.json`: uniform law, clockwise transition 1/2, counterclockwise 1/4, stay 1/4. Current 1/12 along each edge, one cycle affinity log(8), sigma=(1/4)log(2). Partition A/B/B gives aggregate asymmetry exactly zero. `continuous.json` gives sigma=log(2) per time unit. `reversed-protocol.json`: two symmetric exchange kernels with common uniform law, different exchange probabilities 2/5 and 1/5. Same-forward endpoint support asymmetric, correctly declared reverse path KL exactly zero. This is a fresh conditional example, not a reopening or replay of any frozen study. Tests independently enumerate small path laws and reconstruct generated circulations. No measured physical validation or scientific novelty is claimed.
