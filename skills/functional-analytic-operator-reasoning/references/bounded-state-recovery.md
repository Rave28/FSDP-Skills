# Bounded-state deterministic target recovery (W039, v1.1-local)

## Contract
Let X,Y be real Hilbert spaces, T:X->Y bounded linear, g in X, R>0 and epsilon>0 independently justified. Observe y=Tx+e with ||x||_X<=R and ||e||_Y<=epsilon. Target L(x)=<g,x>. Norms are the actual admitted error and state norms, not a fitted stochastic confidence level. The state ball is centered, symmetric and otherwise unrestricted. Translate a known center before applying. No distribution, independence, physical feasibility beyond the ball, or prior likelihood is assumed.

## Exact minimax envelope
For arbitrary estimators delta:Y->R (including nonlinear ones), define worst absolute error over the declared state/error pairs. Then

E* = inf_delta sup_{||x||<=R,||e||<=epsilon} |delta(Tx+e)-<g,x>|
   = sup_{||z||<=R,||Tz||<=epsilon} |<g,z>|
   = min_{h in Y} [R||g-T*h|| + epsilon||h||].

The last minimum gives an optimal linear estimator delta(y)=<h,y>. This is a target error envelope, not a full-state inverse.

Proof: put omega equal to the middle supremum. For every feasible z, the two states +z,-z with errors -Tz,+Tz have the identical measurement zero. Any output at zero has worst error >=|<g,z>|, so E*>=omega. Define the product norm on X x Y as max(||u||/R,||v||/epsilon). On the linear graph G={(z,Tz)}, the functional f(z,Tz)=<g,z> has operator norm omega by definition. Hahn-Banach extends f to the full real product with the same norm. By the Riesz representation theorem on each factor, the extension is <a,u>+<h,v>; its norm under the product norm is R||a||+epsilon||h|| (upper bound by Cauchy-Schwarz; attain using independent aligned vectors, with zero factors allowed). Equality on the graph gives a=g-T*h. Thus there exists h with objective omega. For any h, the estimator error is <T*h-g,x>+<h,e>; independent adversarial choices in the two norm balls attain its absolute upper bound R||g-T*h||+epsilon||h||. Therefore E*<=omega and the minimum is attained. This proof uses the product norm, not compactness of T or an attained primal maximizing state. No minimax result for other noise models is implied.

Operationally: construct a candidate h (upper witness) and a feasible z with ||Tz||<=epsilon (indistinguishable-world lower witness); match or bound their values. If the two differ, report the gap. If the exact minimizer is unknown, the certificate gap still gives a useful estimate. Do not apply the result to a non-symmetric constrained source class by silently replacing it with a ball and calling the bound sharp. A ball containing the class can give a conservative upper bound only; lower witnesses must belong to the original class. Zero radius/noise, non-Hilbert norms, nonlinear targets and stochastic confidence require separate analysis. Do not use this as a substitute for calibrated R and epsilon or field measurements.

## Worked finite example
Take X=Y=R^2 Euclidean, T=diag(1,1/4), g=(1,1), R=1, epsilon=1/2. Put z=(1,2)/sqrt(5), a=(7/15,14/15), h=(8/15,4/15). Then ||z||=1, ||Tz||=1/2, a+T*h=g, and

<g,z>=3/sqrt(5)=||a||+(1/2)||h||.

Hence h is an optimal decoder and the exact minimax error is 3/sqrt(5). The squared target upper bound also has the exact polynomial certificate

9/5 - (x1+x2)^2 = (7/5)(1-x1^2-x2^2) + (8/5)(1/4-x1^2-x2^2/16) + 2(x1-x2/2)^2.

The first two factors are nonnegative on the admitted intersection; the last is a square. The point z saturates. W039 used the existing restricted polynomial identity verifier on the exact coefficients and a corrupted bound of 8/5, which it rejected. This independently checks the finite polynomial identity; the general minimax theorem uses the analytic proof above, not that finite checker.

## Worked infinite example: complementary channels
Let X=Y=l2 direct sum l2, T(u,v)_j=(u_j/j,v_j/j^2), with common and contrast targets L_c=sum u_j/j^2 and L_d=sum v_j/j^2. Both are well-defined and exactly identified noiselessly. L_c is Lipschitz stable because its observation representer has entries 1/j; L_d is not because its required representer has entries 1 in the second channel, not in l2. Finite truncation squared stability constants for L_d equal N; no uniform bound. For L_c they equal sum_{j<=N}1/j^2<=2.

Under the *additional* centered state ball ||(u,v)||<=R, use the decoder sum_{j<=N} y_{d,j}. Its uniform error is at most epsilon sqrt(N)+R sqrt(sum_{j>N}j^-4) <= epsilon sqrt(N)+R/(sqrt(3)N^(3/2)). For 0<epsilon<=R choose N=floor(sqrt(R/epsilon))>=1. Since floor(s)>=s/2 for s>=1, this gives error <=(1+2^(3/2)/sqrt(3))*R^(1/4)*epsilon^(3/4).

For the lower witness take N=ceil(sqrt(R/epsilon)) and v_j=R/sqrt(N) for N<=j<=2N-1, zero elsewhere, u=0. Its norm is R and its observation norm <=R/N^2<=epsilon. Its target >=R/(4*N^(3/2)) >=R^(1/4)*epsilon^(3/4)/(4*2^(3/2)). The two worlds +z,-z with opposing noise yield this lower bound on any estimator. This proves the order Theta(R^(1/4)*epsilon^(3/4)) with stated constants, not a sharp rate coefficient or experimental sensor performance. The decoder is a constructive order-optimal solution; the general theorem above supplies an exact variational optimum.

W039 checked finite rational block witnesses at N=4,16,64,256 and existing finite diagonal representers. The analytic estimates justify the infinite statement; the finite checks alone do not. The operation differs from finite-only filter design by explicitly handling a bounded source class, nonclosed range and uniform convergence/error. Use the finite Signal & Inverse Operator Design owner for ordinary finite decoder synthesis; use Metrology for admitting actual noise/state bounds. No new empirical or model-uplift claim.
