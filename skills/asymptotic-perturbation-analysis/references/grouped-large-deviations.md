# Exponential tilting for independent grouped Bernoulli tails (W038B)

This reference addresses a distinct asymptotic operation: construct the rare-event rate and a finite certificate by changing measure to a law in which the constraint is typical. It is a classical technique; the present adaptation supplies exact finite inequalities and a heterogeneous contrast. It does not estimate probabilities or solve general stochastic processes.

## Finite exact relation

Take independent Bernoulli trials in g groups, n_i trials with fixed p_i in [0,1]. Let S=sum X and N=sum n_i. Choose a rational tilt z>=1. Set Z(z)=prod_i(1-p_i+p_i z)^n_i, q_i=zp_i/(1-p_i+p_i z). Under the product law Q of independent Bernoulli(q_i), on every supported full configuration dP/dQ=Z(z) z^{-S}, including deterministic groups. This follows by multiplication of the Bernoulli likelihood ratios; preserve the joint support.

For integer 0<=k<=ell<=N,

    P(S>=k) <= min(1, Z z^(-k)),
    P(S>=k) >= Z z^(-ell) Q(k<=S<=ell).

Let mu=sum n_i q_i and v=sum n_i q_i(1-q_i). If d=min(mu-k+1,ell+1-mu)>0, Chebyshev on the complement of the integer interval gives Q(k<=S<=ell)>=max(0,1-v/d^2). Otherwise use zero. This yields a fully rational interval certificate without approximating logs or evaluating a rare tail. A supplied tilt/interval is not asserted optimal. A zero lower bound normally means the inequality is inconclusive. Separately handle the exact support endpoints: S ranges from the count with p_i=1 to the count with p_i>0; k at/below the minimum is certain, k above the maximum impossible, k at the maximum requires all nondeterministic trials to succeed and has the corresponding product probability. These endpoint cases are exact, not inferred from a numerical rate.

Use `python -B scripts/tilted_tail.py examples/tilted-tail.json`. Fields `groups` (list of `{n,p}`; n positive int, p exact rational), `k`, `ell`, `z` (exact rational). At most 12 groups, N<=512, rational numerator magnitude and denominator <=1000. The output provides the tilt law, normalization, mean/variance, lower/upper and scope. Do not interpret a loose upper as the exact probability or a zero lower as impossibility. Direct convolution is an appropriate alternative when the exact finite answer is needed.

## Matched large-deviation exponent

For fixed finite types, p_i strictly between zero and one and n_i/N -> alpha_i>0, sum alpha_i=1, let mu0=sum alpha_i p_i and fix mu0<rho<1. Let

    Lambda(lambda)=sum alpha_i log(1-p_i+p_i exp(lambda)),
    I(rho)=sup_{lambda>=0} [lambda rho-Lambda(lambda)].

Lambda is strictly convex, Lambda'(0)=mu0 and Lambda'(+infty)=1. Hence the unique lambda_* >0 satisfies Lambda'(lambda_*)=rho. For k=ceil(rho N), the Chernoff upper bound at lambda_* gives limsup (log P(S>=k))/N <= -I(rho). For the matching lower, choose any small delta>0 with rho+2delta<1, choose lambda_delta with Lambda'(lambda_delta)=rho+delta. Under the corresponding tilted law the normalized mean tends to rho+delta, variance is O(N); Q(k<=S<=floor((rho+2delta)N))->1 by Chebyshev. The likelihood ratio on that event is at least exp[N Lambda_N(lambda_delta)-lambda_delta floor((rho+2delta)N)]. Thus liminf >= Lambda(lambda_delta)-lambda_delta(rho+2delta). Send delta down to zero using continuity. This proves the matching limit, not just a log-probability fit. At rho=1, exact product gives rate -sum alpha_i log p_i; rho<=mu0 has zero upper-tail exponential rate (at equality use the same small positive tilt lower argument). A uniform positive exponent is not established for rho_N approaching the mean or for p_i varying with N; those are distinct limits. Deterministic groups may be separated and the interior condition reformulated rather than using a nonexistent finite saddle.

## Mean matching is not joint-law matching

At z>1, p -> log(1-p+p z) is strictly concave. For nonidentical group probabilities, Lambda_hetero(lambda)<log(1-mu0+mu0 exp(lambda)) at lambda>0. Evaluating the hetero variational expression at the optimizing homogeneous lambda shows I_hetero(rho)>D_Bernoulli(rho||mu0) for mu0<rho<1. This is a strict exponential-rate contrast despite the same mean. Finite upper/lower probabilities are not ordered by this statement at every k,N. More importantly, identical trial marginals do not imply independence: let all X_i=1{U<=p_i} for a single shared uniform U. P(all succeed)=min_i p_i, independent of N for fixed p_i; under the independent law it is product p_i^{n_i}. The rate can change from strictly positive to zero. Do not use the product tilt on a dependent process. For Markov path laws or other dependent regimes derive the actual likelihood ratio and tilted typical event anew; stationary flux and sequential statistical coverage remain with their distinct owners.

## Transfer case

In the mixed-thinning example in Certified Generative Observer, fixed exposure j=N/2 gives S_A=3/4, S_B=2/3. Nonseed reveal probabilities are 1/4 and 1/3. For a large sequence with fixed seed count and balanced classes, their sample count M=N-m has limiting group weights 1/2, and fixed exposure j=N/2 gives the same probabilities. The local fixture uses a balanced group count M with those probabilities directly; the displayed N in the tail helper is that trial count, not the stopped cascade population. For rho=1/2, I_hetero approximately 0.09623749 and homogeneous I approximately 0.09534490. Numerical values are illustrative; the strict inequality and limit follow from the proof. Exact convolution at counts 40,100,200,400 checks finite rational intervals. The independent all-success probability is (1/12)^(M/2), versus 1/4 with shared uniform. This is a new scoped contrast using the heterogeneous survival mechanism, not a theorem about the final cascade K or the public Granovetter paper's endpoint rate.
