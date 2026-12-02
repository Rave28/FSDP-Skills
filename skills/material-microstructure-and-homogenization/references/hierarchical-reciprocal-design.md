# Exact reciprocal-property hierarchy and boundary-aware inverse design

## Model and input

Use for two **scalar** positive laws in two dimensions on the same geometry, with ideal periodic homogenization and arbitrarily separated laminate scales. The first coefficient is k(x), taking two positive phase values k1 and k2 in fixed fractions f and 1-f. The second nominal law is l(x)=1/k(x), in compatible normalized reference units. This includes a scalar conduction/antiplane-shear analogy, not general elasticity. Use dimensionless or consistently scaled quantities; a numerical reciprocal relation between unrelated dimensional properties is not justified. Assume no contact resistance. Boundary modes below describe macroscopic field/flux constraints, not a finite specimen or device geometry.

Run `python -B scripts/hierarchy.py examples/reciprocal-hierarchy.json` (stdlib exact rational arithmetic). Use `mode: pair` to require exact nominal primary and secondary responses under zero transverse gradient. Use `mode: thresholds` to require lower bounds on the declared boundary-dependent responses, optionally under reciprocal-property uncertainty. Common fields: `phase_values` (two strictly positive exact rationals), `fraction` in [0,1], `primary`, `secondary` (strictly positive exact rational targets), optional `coupling_max` in [0,1] (default 1, no additional cap). Thresholds mode only: `primary_boundary`, `secondary_boundary` each `gradient` (default) or `blocked`, and `reciprocal_error` delta in [0,1) (default 0). `blocked` means transverse *macroscopic flux* equals zero. The cap is on the primary tensor's normalized off-diagonal coupling, and thus also the nominal reciprocal tensor's. Do not claim a cap on the actual uncertain second tensor's coupling. Use the same rational input restrictions as the original helper; unknown fields and JSON floats are rejected. Endpoint fractions are pure phases. Output fractions and radical descriptors are exact, not rounded angles. No evaluation of arbitrary expression strings.

## Necessary joint constraints

Write H=(f/k1+(1-f)/k2)^(-1), V=f*k1+(1-f)*k2, d=VH. For the scalar periodic corrector the energy principles imply H I <= K <= V I in Loewner order. In 2D take J to be the 90-degree rotation. If g is a curl-free microscopic field and j=k g is divergence-free, Jj is curl-free and Jg is divergence-free. They satisfy the reciprocal law. Their macroscopic averages therefore give L J K=J, or L=J K^(-1) J^T=K/det K. This assumes the two scalar laws share geometry and the admissible periodic field conventions.

Let p=K_11 and q=L_22=(K^(-1))_11, measured under zero transverse gradient in the two orthogonal directions. Then eta=abs(K_12)/sqrt(K_11 K_22) obeys pq=1/(1-eta^2). For every eigenvalue lambda in [H,V], lambda+d/lambda <= H+V, since (lambda-H)(lambda-V)<=0. Apply this matrix inequality to direction 1. Consequently the complete necessary set is

- H <= p <= V and 1/V <= q <= 1/H;
- pq >= 1;
- p+d q <= H+V;
- pq*(1-cap^2) <= 1.

Each violated inequality is an exact obstruction, not a solver failure. Sufficiency below concerns ideal hierarchical homogenization, including the scale-separated limit, not arbitrary finite physical specimens.

## Construct a common-geometry witness

Choose the primary tensor K*= [[p, c],[c,d q]], with c=sqrt(d(pq-1)) >= 0. Its determinant is d. Its trace tau=p+d q and eigenvalue gap squared Delta=tau^2-4d=(p-dq)^2+4c^2 are rational. It is SPD; the trace bound and determinant ensure lambda_-,lambda_+ in [H,V]. Set L*=K*/d. This realizes the desired nominal pair and coupling exactly. The determinant restriction here belongs to the chosen sufficient witness; it is **not** a claim that every possible geometry has determinant d.

For V>H choose the outer layer normal to be a unit vector in the high-eigenvalue direction of K*. If Delta>0 the projector P=(K*-lambda_- I)/sqrt(Delta) identifies that direction exactly; no numerical eigenvector is required. If Delta=0 choose the fixed x axis. In that eigenframe build two first-level laminates of the original scalar phases, each using fraction f: diag(V,H) with normal along the low axis, and diag(H,V) with normal along the high axis. Mix the first with outer fraction

`t=(V-lambda_-)/(V-H)=(V-tau/2)/(V-H)+sqrt(Delta)/(2*(V-H))`.

The spectral bounds ensure t lies in [0,1]. The outer normal effective coefficient is 1/(t/V+(1-t)/H)=d/lambda_-=lambda_+, and the tangential coefficient is t H+(1-t)V=lambda_-. Rotate back using P. Both first-level cells have the same inventory, so outer mixing retains f exactly. Skip zero-volume children; if V=H the coefficient is uniform and no orientation or second level is necessary. Applying the reciprocal law to the same hierarchy gives L* (or equivalently applying the scalar laminate rule at each level proves the same relation). Output `outer_fraction` as the triple (constant, sqrt_coefficient, radicand), `trace` and `eigenvalue_gap_squared` for the eigenprojector. The two tensor off-diagonal entries are nonnegative square roots of their `offdiag_squared`; the diagonals are rational. Thus the descriptor is an exact algebraic construction even when the eigenframe is irrational.

## Boundary-aware threshold and uncertainty extension

If transverse macroscopic flux is blocked, minimizing the positive quadratic energy over the transverse gradient yields a Schur complement. The primary and nominal secondary blocked responses are 1/q and 1/p respectively, by reciprocal duality. Therefore the product of the two responses is pq for gradient/gradient; exactly 1 for gradient/blocked or blocked/gradient; and 1/(pq) for blocked/blocked. With any blocked mode it is <=1. A material with large gradient response can be worse in a blocked experiment; do not optimize one and claim the other.

For the uncertainty band `(1-delta)/k(x) <= l_actual(x) <= (1+delta)/k(x)` on the unchanged geometry, monotonicity of the homogenized quadratic energy gives `(1-delta)L <= L_actual <= (1+delta)L`. Both a prescribed gradient and the Schur-complement minimum preserve this order and uniform scaling. The lower bound is attained by the admissible uniform scaling l_actual=(1-delta)/k. Hence a requested secondary lower threshold S is guaranteed exactly when the nominal response is at least S/(1-delta), for this uncertainty class. No material is assumed to satisfy this class without evidence.

For thresholds P,S define a=max(H,P), b=max(1/V,S/(1-delta)).

- In gradient/gradient, test a<=V, b<=1/H, a+d b<=V+H, a b(1-cap^2)<=1. They are necessary for any feasible pair. If ab>=1, select p=a,q=b; all pair constraints hold and monotonicity of 1-1/(pq) proves minimum coupling squared 1-1/(ab). If ab<1, select p=a,q=1/a. This dominates both thresholds and satisfies the spectral/trace constraints since a in [H,V]; it attains coupling zero. In this case the product lower bound is not a threshold obstruction.
- With at least one blocked mode, the spectral individual bounds and ab<=1 are necessary: both actual boundary responses are bounded below by the clipped targets, their nominal product is <=1, and the worst-case second scaling is admitted. They suffice: choose p=a,q=1/a, hence both boundary modes agree, both targets are met after scaling and coupling is zero. Any nonzero coupling is unnecessary for attaining these thresholds. The exact minimum coupling is zero.

The result is a complete feasibility decision and minimum-coupling witness within the ideal class, rather than independent optimizations of the two properties. The algebraic construction proof covers all admitted rational inputs; finite tests are only implementation checks.

## Certificate replay and adverse cases

Run `scripts/hierarchy.py` on an object `{ "mode": "verify", "request": <original request>, "certificate": <returned result> }`. The verifier evaluates necessary inequalities and checks the supplied p,q witness, determinant/trace/radical identities, selected boundary performance, worst-case guarantee and minimum coupling. It does not invoke the solver or require the particular optimal pair chosen by it. Infeasible outputs contain exact contradictory inequalities with both sides; a forged or stale certificate is rejected. The verifier shares rational algebra with the constructor, so independent tests exercise the preserved original laminate operator, both reciprocal phase assignments, boundary responses, and exact symbolic radical construction.

Worked example: k1=1/4, k2=7/2, f=6/13 gives H=1/2,V=2,d=1. Choose p=q=25/24 and cap=7/25. K*=L*=[[25,7],[7,25]]/24, eigenvalues 4/3 and 3/4, outer fraction 5/6, normal at 45 degrees. Gradient responses are 25/24; the blocked responses are 24/25. Both thresholds 25/24 are infeasible whenever either boundary is blocked. Individually attainable p=q=2 fail the trace bound even with cap=1. With primary threshold 1, secondary threshold 1, delta=1/5 and gradient modes, nominal q>=5/4 requires eta^2>=1/5; cap=2/5 is inadequate.

## Historical source binding and scope

Recovered FPMR-004 from `ChatGPT_Research-Context-Recovery_20261130-2205.md` (vault object SHA-256 b580efb56f487f5684dd954415f5edaf3d70fdbdddd216d73b5548e1ba327270, lines 1634-1993). The prior result contains the reciprocal duality, gradient target region, two-level realization, blocked-boundary counterexample and nominal reciprocal-error bound. Re-derived the arguments here in unnormalized H,V units and extended the inverse threshold decision to all four boundary combinations with a sharp robust guarantee and exact executable certificate. Historical test counts are not new runs. A11's recovered research card (SHA-256 4d192b10ff42e0dd3764cd36a401c05324889b3f2a06cf1070c04d0c4d42277e) reports diffraction-equivalent materials with different mechanical properties but lacks the full original structures and stiffness matrices; retain as a conditional lead only. Do not infer that this hierarchy constructs that diffraction counterexample.

The scalar duality, ideal sequential lamination and energy bounds are mathematical tools, not claims of novel prior art, field validation, measured model benefit, or a manufacturing guarantee. No support for general elasticity, finite scale separation, interfacial losses, sensor diffraction equivalence, or independent measured properties is supplied by this helper.
