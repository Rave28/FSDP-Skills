# Nonreversible tracer flux certificates

## Scope and preparation

Use a finite stationary continuous-time exchange model, with positive fixed pool amounts x_i, row generator Q (nonnegative off-diagonal entries, Q1=0), x^T Q=0, and independently admitted exit-rate cap Lambda>0: -Q_ii<=Lambda. The tracked mass is closed; maintaining a stationary circulation can require physical driving, so do not infer thermodynamic equilibrium or a feasible isolated chemical reactor. A passive, well-mixed, label-neutral preparation changes the label fraction in all A pools by the same known contrast, not Q or amounts. Subtract the baseline label and normalize by that contrast. For disjoint A,B, observe F_AB(t)=sum_{i in A,j in B} x_i (exp(tQ))_ij (amount); target J_AB=sum x_i Q_ij (amount/time). The flux is through direct A->B transitions, not all paths ending in B. For a cut B=A^c stationarity implies J_AB=J_BA and F_AB(t)=F_BA(t) for every t. For a directed pair with other pools present, define K_AB=J_AB-J_BA. The corresponding measured contrast is F_AB(t)-F_BA(t), from two matched preparations or another admitted equivalent readout.

## Uniformize and cancel path orders

Let P=I+Q/Lambda. It is stochastic and preserves x. Set f_k=sum_{i in A,j in B} x_i(P^k)_ij. Then f_0=0, f_1=J_AB/Lambda, 0<=f_k<=M=min(M_A,M_B). For signed current replace f_k by f_k(AB)-f_k(BA), whose absolute value is <=M (not 2M); f_1=K_AB/Lambda. Use any independently admitted larger M if needed. Uniformization gives F(t)=exp(-Lambda*t)*sum_{k>=1}(Lambda*t)^k f_k/k!.

For m points t,2t,...,mt, let mu=Lambda*t, w_i=(-1)^(i+1) binomial(m,i), D_m=sum_i w_i exp(i*mu) F(it)/(it). The expansion is

D_m=J+Lambda*sum_{r>=m} mu^r f_(r+1) c_r/(r+1)!, c_r=sum_i w_i i^r.

Here c_0=1, c_r=0 for 1<=r<m and c_r=(-1)^(m+1) m! S(r,m) for r>=m (S counts set partitions, so the sign is fixed). Inclusion-exclusion counts onto functions and proves the identity. Thus path orders 2..m are removed exactly; orders above m remain. Summing the absolute coefficients with a common f_k bound yields

B_m=Lambda*M*int_0^1 (exp(mu*s)-1)^m ds <= Lambda*M*(exp(mu)-1)^m/(m+1).

The inequality follows from convexity of exp on [0,mu]. For nonnegative f_k the bias D_m-J has sign (-1)^(m+1). Hence odd m gives [D_m-B_m,D_m], even m gives [D_m,D_m+B_m]. For signed current use [D_m-B_m,D_m+B_m] regardless of parity. Intersect physical bounds J in [0,Lambda*M] or K in [-Lambda*M,Lambda*M]. These are outer certificates, not general sharp compatibility intervals. More time points can increase the absolute-weight error sum; do not presume a high extrapolation order is better.

## Stronger cut-specific certificates

With B=A^c, an endpoint A->B requires at least one A->B crossing. A stationary P-chain has expected one-direction crossing count k f_1 in k steps; hence f_k<=k f_1. This gives |D_m-J|<=J*(exp(mu)-1)^m, with the same one-sided sign. Writing beta=(exp(mu)-1)^m, odd order permits J>=D_m/(1+beta), even order permits J<=D_m/(1-beta) only if beta<1. The additive certificate remains valid without that denominator condition.

An independent single-lag bound is stronger than simply using the one-event contribution. Let a_i(t) be the label fraction from initially labeling A; stationarity and positivity imply 0<=a_i<=1. F=sum_{i in B} x_i a_i=sum_{i in A}x_i(1-a_i). The local label balance gives F'=sum_{i in A,j in B}x_i Q_ij a_i - sum_{i in B,j in A}x_i Q_ij a_i. Therefore J-2*Lambda*F<=F'<=J. Integrate from F(0)=0 to obtain

F(t)/t <= J <= 2*Lambda*F(t)/(1-exp(-2*Lambda*t)).

The upper bound is attained on an actual two-pool equal-mass symmetric network with both exit rates Lambda. It cannot be uniformly tightened across the entire class without extra constraints; no sharpness claim for every prescribed mass/topology or for the lower bound. It also applies to nonreversible cuts. Do not use it for a pair A,B not forming a whole cut: indirect paths invalidate the crossing and balance arguments. In particular F_AB(t)>0 need not imply J_AB>0.

## Measurement errors and finite apertures

For a known absolute bound epsilon_i on the raw observation F(it), the contrast error is bounded by E_m=sum_i |w_i| exp(i*mu) epsilon_i/(it). For a signed contrast, use a bound for the difference from its shared primitive errors; two raw independent or dependent hard bounds can always be summed. Common calibration must be propagated upstream; the helper does not infer gains, offsets, preparation, time errors or independence. Replace D_m by its outward interval [Dlo,Dhi], using its lower endpoint for lower bounds and upper for upper bounds. Intersect prefixes and cut single-lag bounds. A nonempty intersection does not prove CTMC compatibility. Empty necessary-bound intersection implies inconsistency with at least one admitted premise or observation.

The finite-window extension requires a specific acquisition kernel. For a common positive base weighting rho(s) with integral one, supported on [a,b], a>0, measure Y_i=int rho(s) exp(Lambda*i*s) F(i*s)/(i*s) ds, i=1..m. These are time-dilated weighted windows, NOT ordinary contiguous averages. The same binomial combination is int rho(s) D_m(s) ds, so the sign remains and the above bounds hold with mu=Lambda*b (or integrate the tighter tails). If |raw error at is|<=epsilon_i over the window, the readout contribution is bounded by sum |w_i| epsilon_i exp(Lambda*i*b)/(i*a); add actual quadrature, sensor-transfer and timing error. If a calibrated first-order sensor has memory, derive the weighted integral correction by integration by parts, including endpoints and weight derivatives, or obtain an admitted raw F envelope. Ordinary unweighted averages or asynchronous preparations do not meet this contract automatically. The current helper implements point readings only.

## Hidden direction and negative results

For stationary time reversal Q*=diag(x)^(-1) Q^T diag(x), a same-cut autocorrelation/retention curve is identical for Q and Q*. In fact F_AB(t;Q*)=F_BA(t;Q), equal for complementary cuts; no number of such cut measurements, even all cuts at all times, identifies the orientation. Pair-specific cross readouts can resolve it. For a three-pool directed cycle with equal unit amounts and rate r, forward minus backward pair transfer equals (2/sqrt(3))*exp(-3rt/2)*sin(sqrt(3)*rt/2), whereas the true direct current is r. The finite-lag difference vanishes at 2*pi/(sqrt(3)*r) and then changes sign. A nonzero finite-lag antisymmetry refutes detailed balance under the admitted model, but its sign is not by itself a certificate of direct-current direction. Use a signed interval excluding zero; a spanning interval is inconclusive, not proof of exact ambiguity or reversibility. The prior no-rate-cap obstruction for two delayed cut readings persists because reversible models are a subclass. No claim here that a rate cap can be learned from a quiet trace.

## Helper contract

Run `python -B scripts/uniformized_flux.py examples/nonreversible-cut.json` or `examples/nonreversible-current.json`. Required JSON fields: `mode` (cut, directed, current), positive `rate_cap`, `mass_cap`, `step`, `readings` (1..8 objects with `value` and nonnegative `error`), implicit lags i*step. All numeric literals must be integers or bounded decimal/fraction strings; JSON decimal literals are preserved as strings, not binary floats. Require Lambda*m*step<=8. `mass_cap` is an admitted upper bound on min of the two stationary pool totals, not a fitted number. Readings are normalized transferred amounts, not fractions unless mass units were normalized too. For mode current, value/error concern the actual signed difference. Exact rational arithmetic and a Taylor exponential enclosure with a geometric tail give outward intervals, including the decimal display. There is no floating-point optimization inside this helper. Status `OUTER_BOUND` (exit 0), `INCONSISTENT_WITH_BOUNDS` (exit 3) or `INVALID_INPUT` (exit 2). Prefixes report cumulative intersections, not independently sharp intervals. The 96-term positive Taylor sum and tail enclosure are rounded outward at 24 decimal places; very small arguments may cause a cut denominator to enclose zero, in which case the corresponding bound is omitted. This tool is not a CTMC fitting, chemical kinetic, thermodynamic, noisy calibration or full-record exact feasibility solver. Finite physical implementation requires independent rate-cap and label-readout evidence.

Known basis: uniformization (Jensen), e.g. https://pmc.ncbi.nlm.nih.gov/articles/PMC2818752/ and https://www.sciencedirect.com/science/article/abs/pii/S0166531617301451 ; time reversal and stationary currents are established Markov theory. Binomial extrapolation is a known mathematical technique. The combined one-sided Poisson tail, cut improvement, finite-aperture and signed-current certificates are derived here. No global novelty or field-performance claim.
