# Exact Markov-additive path measure change (EV06)

**Trigger:** the original finite-state path law makes a rare or constrained event hard to evaluate and a useful alternative law may be constructed. Prefer exact direct dynamic programming when it is already adequate. Use the positive eigenfunction transform to preserve the full likelihood, not a generic exponential factor on an endpoint or a final score.

Let P be a row-stochastic finite kernel, r(i,j) a bounded transition reward, z>0, and A_z(i,j)=P(i,j) z^r(i,j). Suppose a strictly positive vector h and lambda>0 satisfy A_z h=lambda h. Define Q(i,j)=A_z(i,j) h(j)/(lambda h(i)). Each row sums to one and Q has exactly P's support. For X_0=x and S_n=sum of the n transition rewards, conditional expectation yields the martingale

    M_n = z^S_n h(X_n)/(lambda^n h(x)).

On every positive-probability path the full inverse likelihood is

    L_n = lambda^n z^(-S_n) h(x)/h(X_n).

Hence P(A)=E_Q[1_A L_n] for every event measurable by n. The same identity holds on a partition by prefixes stopped at an admitted bounded stopping time tau with L_tau. Do not infer an identity for an unbounded stopping law without checking infinite paths, integrability and the required limiting argument. The endpoint h ratio does not cancel in an ordinary fixed-start finite-horizon calculation.

For a positive finite kernel, let pi_Q be its stationary distribution and a_z=sum_i,j pi_Q(i)Q(i,j)r(i,j). By the ergodic theorem Q(|S_n/n-a_z|<=eps)->1 for fixed eps>0. Bounds on L_n using the positive finite h and z give, taking n->infinity before eps->0, a local log-probability exponent log(lambda)-a_z log(z). This is a local band rate with that limit order, not a universal threshold tail formula, asymptotic prefactor, or physical reliability guarantee. For sparse kernels verify the actual ergodic class before applying the band statement. If only the finite path identity is needed, positivity of every transition is not required.

## Executable small rational models

`python -B scripts/markov_tilt.py examples/markov-tilt.json --start 0 --steps 1`

`python -B scripts/markov_tilt.py examples/markov-edge-tilt.json --start 0 --steps 4`

The input is `{P,rewards,z,h,lambda}`. Use square matrices, exact integer or rational-string probabilities, z/h/lambda, integer edge rewards (including negative), and a given positive exact eigenpair. This helper validates stochasticity, positivity and eigenrelation, constructs Q and independently propagates finite joint distributions of endpoint and accumulated reward under P and Q, then verifies the likelihood lift. The small bounded domain is at most 16 states, |reward|<=16, at most 64 steps for dynamic programming; `path()` handles individual paths up to 128 transitions. It is not an eigensolver, an empirical estimator, variance-optimality certificate, or an LDP solver. Large or untrusted inputs need separate resource and security controls. Do not conflate the mathematical existence of a proposal with the ability to sample it in a physical system.

Original two-state witness: P=((3/4,1/4),(1/2,1/2)), r(i,j)=j, z=10/3, h=(1,3/2), lambda=2. Q=((3/8,5/8),(1/6,5/6)); omitting h(x)/h(X_1) gives total weighted mass 9/8 starting from 0. The normalized result is 1. The included three-state signed-edge example uses h=(1,2,4), z=2, lambda=1; P rows=(1/3,1/6,1/2), Q rows=(1/6,1/3,1/2), rewards rows=(-1,0,-2),(0,1,-1),(1,2,0). It changes both state space and reward semantics; tests compare enumerated path sums with dynamic programming and verify a bounded hitting-time partition. No new model behavior or global novelty inferred. Source: V1.4a `science/THEORY.md` T2-T3 and `evidence/stochastic_results.json`; extension derived for integer edge rewards in this candidate. Certified Generative Observer owns construction of a suitable martingale/eigenfunction; Asymptotic Analysis owns moving-limit validity. No mandatory new Skill stack.
