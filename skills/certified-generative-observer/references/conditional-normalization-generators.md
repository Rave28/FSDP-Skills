# Generate stochastic invariants by conditional normalization (EV06)

Use when several stochastic questions share a conditional expectation structure, a conserved quantity is hidden in a stopped law, or a rare-event tilt needs the actual intermediate normalization. Prefer a direct proof for one adequate result. Do not infer a martingale from numerical invariance of the mean alone.

## Conditional factorial normalization

In a complete monotone threshold cascade with N individuals, s fixed initial seeds, and independent labelled thresholds, define S_j=P(T>j)>0 and U_j the number of nonseeds with T>j. Extend the reveal filtration through fixed j even after the cascade stops. For identical threshold laws, conditional thinning is binomial with probability S_(j+1)/S_j. Thus for integer r>=1, with (u)_r the falling factorial,

    E[(U_(j+1))_r | F_j] = (U_j)_r (S_(j+1)/S_j)^r,
    M_j^(r) = (U_j)_r/S_j^r

is a martingale wherever denominators are positive. For F(x)=1-(1-x)^beta and beta=1/r, S_j^r=1-j/N. At the bounded stopping time tau=min(K,N-1) use U_tau=N-K for K<N and U_tau=0 for K=N. Optional stopping gives

    N E[(N-K-1)_(r-1) 1{K<N}] = (N-s)_r.

Consequences: r=1 gives P(K=N)=s/N at beta=1; r=2 gives E[K]=2s-s(s+1)/N+P(K=N) at beta=1/2; higher r give distinct linear identities but do not independently identify all moments. Keep the terminal boundary contribution. The same normalization works for independent nonidentical survival laws via Z_i(j)=1{T_i>j}/S_i(j) and products over distinct individuals, in the filtration of their independently revealed indicator histories. A sum of products yields elementary symmetric generators; it is not an identical binomial count law. For a bounded stopping time within positive denominators, expectation of the product equals its initial value. Dependent thresholds defeat the product step: two identical Bernoulli survival indicators with marginal 1/2 give E[(U)_2]=1 rather than 1/2 for independent indicators. This is a precise counterexample, not a universal ban on dependent martingales.

## Eigenfunction normalization on a distinct family

For finite Markov kernel P, bounded edge reward r(i,j), z>0 and positive A_z h=lambda h with A_z(i,j)=P(i,j)z^r(i,j), the normalized process z^S_n h(X_n)/(lambda^n h(X_0)) is a martingale. Its exact finite change-of-law kernel Q(i,j)=A_z(i,j)h(j)/(lambda h(i)) and inverse path likelihood lambda^n z^(-S_n) h(X_0)/h(X_n) supply a path-law bridge; the bounded stopping identity follows from a partition of stopped prefixes. The final h factor is essential: for P=((3/4,1/4),(1/2,1/2)), z=10/3, h=(1,3/2), lambda=2, reward r(i,j)=j, omission gives mass 9/8 at one step from state 0. Exact finite identity, rare-event estimation, and the local asymptotic band theorem are distinct consequences with different obligations. Require actual tilted ergodicity and limit order for the band result; do not infer a general LDP or unbounded stopping theorem. Use Rare Event for the rational path-law helper and Asymptotic Analysis for rate analysis where relevant.

The common generator is conditional normalization, not an assertion that iid empirical-law tilts and Markov eigenfunction tilts share all hypotheses. Construct the appropriate intermediate object, prove conditional expectation and support, identify the stopped/boundary contribution, then lift each consequence to its own original target. Source: V1.4a `sources/v14/science/RESULTS_AR.md` T1 and `science/THEORY.md` T2-T3. Exposed mathematical examples; no novelty claim, new installation or measured GPT gain. Preserve the existing generative-observer operations and their prior references; this is an optional additive reference, not a replacement of proof-guided exploration or interaction-order methods.
