# Mixed factorial moments and terminal corrections

Use only when the original process has an explicitly justified thinning law, a filtration and an admissible stopping boundary. General stochastic processes can have other generators. Do not treat observed marginal survival curves as conditional independence.

## Conditional generator and stopped law

Let N=m+a+b, with m>=1 fixed initially active seeds, a and b independent nonseeds in two classes. Nonseed thresholds are independent integer-valued T in {1,...,N}, class survival S_g(j)=Pr(T_g>j), S_g(0)=1, S_g(N)=0. Assume S_g(j)>0 for j<N. Reveal thresholds by increasing j; U_g(j) counts survivors. Conditional on the revealed history at j, U_g(j+1) is Bin(U_g(j),S_g(j+1)/S_g(j)); the two groups thin independently. For nonnegative integers r,s, (u)_r denotes falling factorial, and

    M_j = (U_A(j))_r (U_B(j))_s / (S_A(j)^r S_B(j)^s), 0<=j<=N-1.

The mixed factorial moment formula of independent binomials gives E[M_{j+1}|F_j]=M_j. At the least stable cascade size K, obtained by starting at m and iterating m + count(T_i <= current), the sequential reveal first stops at j>=m with N-U_A(j)-U_B(j)=j. If no such j<N, K=N, U_A(N-1)=U_B(N-1)=0. Therefore tau=min(K,N-1) is a bounded stopping time; optional stopping gives E[M_tau]=(a)_r(b)_s. The denominator never reaches zero. A first passage beyond N-1 is not evaluated at j=N. For r=s=0 M is constant 1. For positive order, full-cascade contributions vanish. These are exact mathematical identities, not estimates of real social behavior.

## New heterogeneous mean consequence

Suppose S_A(j)S_B(j)=1-j/N for j<N. This includes Beta powers with exponents summing to one, but no common beta or identical threshold distributions are required. Let u=N-K and d=U_A(tau)-U_B(tau). For K<N, 4 U_A U_B = u^2-d^2; on full spread the product is zero. The (r,s)=(1,1) identity yields

    a b = (N/4) E[u - d^2/u * 1{K<N}].

Define the quotient term to be zero at K=N. Rearranging:

    E[K] = N - 4 a b / N - E[d^2/(N-K); K<N].

This gives E[K] <= N - 4 a b / N; for balanced a=b=(N-m)/2, it is <= 2m-m^2/N. The nonnegative imbalance correction is exact and cannot generally be discarded. The seed homogeneous second factorial identity in R3 is another consequence of the same conditional eigenmode mechanism, using U(U-1) rather than U_A U_B; it gives E[K]=2m-m(m+1)/N+Pr(K=N) for S(j)^2=1-j/N. Do not substitute it for the heterogeneous formula. The independent-threshold assumption matters; identical survival marginals can coexist with correlated thresholds and violate the binomial transition law. For example, with two perfectly correlated surviving indicators, E[U(U-1)]=2S instead of 2S^2. Neither moment normalization follows under that rival law.

## Reusable rational fixture and checks

Choose S_A(j)=1-j/(2N), S_B(j)=(1-j/N)/S_A(j) for j<N, and set both to zero at N. Both are positive nonincreasing before N (S_B(j)=2(N-j)/(2N-j)); they define independent threshold laws, not approximations to beta powers. The script `python -B scripts/mixed_thinning.py examples/mixed-thinning.json` computes a small exact rational DP over (j,U_A,U_B), preserving the full stopping distribution and factorial modes through orders 3 in each class. Input fields `seeds,n_A,n_B,survival_A,survival_B`; class counts sum to N in 2..16, each survival list has N+1 exact entries, starts at one, is nonincreasing, remains positive through N-1 and ends at zero. `cross_identity` is null if the special product law does not hold; factorial identities still hold for the admitted other laws. This reference's proof covers all fixed finite N and integer orders, not only the bounded helper. Compare exact DP with labelled threshold assignments and original closure iteration for small sizes. A DP output is not a field measurement, a proof of independence, or an independent model trial. At fixed j the number revealed is a sum of independent Bernoulli trials; this is a separate statistic from the stopped cascade size and can be handed to asymptotic-perturbation-analysis for grouped change-of-measure bounds. Do not condition a fixed-time count on having reached that time and reuse unconditional independence.
