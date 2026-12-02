# Scoped perturbation constructions and proof contracts

## Exact input model

Modes `balances`, `branch`, `boundary_layer`; all required fields appear in the examples. Numeric coefficients are integer JSON values or exact rational strings such as "-3/10", not floating-point approximations; numerator and denominator magnitudes <=10^15. The polynomial equation is sum of `coefficient * epsilon^m * x^n = 0` with terms `[m,n,coefficient]`, <=32 terms, m=0..24, n=0..12. Combine duplicate monomials exactly, remove zeros; refuse an identically zero polynomial. Epsilon>0. This is a finite rational-polynomial model, not arbitrary analytic functions.

## Leading balances: derive and isolate

Set x=epsilon^p y with y->c finite nonzero. Every monomial has order m+np. Divide by epsilon^q, q=min(m+np). If the minimum occurs only once, the limit cannot vanish for c!=0. Therefore the candidate p values are pairwise intersection slopes for differing n, filtered to ties at the minimum. For each candidate, leading polynomial H(y) is the sum of tied terms. Strip any factor y^k (the zero root is not a nonzero leading coefficient). Isolate all real roots of the remaining rational polynomial via exact SymPy real-root isolation, with multiplicities; endpoints are rational intervals, degenerate intervals for exact recognized roots. A simple root yields a local real branch by the implicit function theorem applied to the rescaled polynomial below. A multiple root is only a candidate. This enumeration is complete for nonzero finite leading coefficients of the declared single-power form, not for logarithmic/transseries scalings, x identically zero, nor every solution branch. Negative p means a diverging scale.

Example x^3+epsilon*x-epsilon^2=0: p=1/2 has H=c^3+c, no nonzero real root; p=1 has H=c-1, simple c=1. A naive x=epsilon^(2/3) balances two terms that are not minimal and is invalid. Multiple root example (x-epsilon)^2+epsilon^3=0 has leading c=1 at p=1 but no real branch for epsilon>0. A leading polynomial with nonreal roots or a multiple root must not be called a solution.

## Uniform branch certificate

`branch` supplies rational p,c,radius,s_max with 0<radius<|c|, 0<s_max<=1, p denominator <=12 and |p|<=24. Let L=denominator(p), epsilon=s^L, G(s,y)=sum a*s^[L(m+np-q)]*y^n. All shifted exponents are nonnegative integers. At s=0, G(0,c)=H(c)=0 is checked exactly. Bound G_y on [0,s_max] times [c-radius,c+radius] by exact monomial interval arithmetic, using correct even-power intervals across zero. If that derivative has one strict sign and absolute value >=m>0, G is strictly monotone in y on this box. Aggregate the residual G(s,c) by s exponent. If k is its first nonzero order, K=sum |a_j| s_max^(j-k) gives |G(s,c)|<=K*s^k. For identically zero residual use K=0. If K*s_max^k<=m*radius, the signs at the endpoints bracket a root at each s (possibly exactly on an endpoint). Monotonicity proves uniqueness there, and the mean value theorem proves |y(s)-c|<=K/m*s^k. Relative error of x with respect to c*epsilon^p is <=K/(m*|c|)*s^k, valid for 0<epsilon<=s_max^L. The certificate is local to the stated y interval, not global uniqueness among all x. `INCONCLUSIVE_CERTIFICATE` means this bound is too weak, not that the branch fails. Subdivision or a better representation can tighten the derivative interval.

Example above p=1, c=1, radius=1/4, s_max=1/4: G=y-1+s*y^3. G_y>=1, residual=s. Unique root in [3/4,5/4], |x/epsilon-1|<=epsilon. This is a conservative uniform error, not an exact expansion coefficient.

## Boundary-layer construction with an exact residual-to-error theorem

`boundary_layer` supplies 0<delta<=1, polynomial `forcing` in ascending powers of x (<=31 coefficients), scalar rational `left`, `right` Dirichlet values, and expansion `order` m=0..16. Original BVP on x in [0,1]:

    -delta^2 u'' + u = f(x), u(0)=a, u(1)=b.

Define P_m=sum_{j=0}^m delta^(2j) f^(2j)(x). The residual is exactly R= -delta^(2m+2) f^(2m+2)(x). Let A=a-P_m(0), B=b-P_m(1), q=exp(-1/delta). The two homogeneous layer functions exp(-x/delta), exp(-(1-x)/delta) have amplitudes (A-q*B)/(1-q^2), (B-q*A)/(1-q^2). For delta>0 the denominator is positive and the resulting U satisfies both boundary values exactly. Since the layers solve the homogeneous equation, the residual remains R. For e=u-U, e has zero boundary values and -delta^2 e''+e=-R. At a positive interior maximum e''<=0, so e<=||R||_infinity; apply the same argument to -e. Thus ||u-U||_infinity<=||R||_infinity<=sum absolute coefficients of R. A solution exists (constant-coefficient linear Dirichlet ODE), unique by the same principle. The rational polynomial bound is rigorous for the analytical U, not a guarantee for its floating-point evaluation. Exponential amplitudes are returned symbolically rather than rounded.

For f=x^4, delta=1/10, order 0 gives error <=3/25=0.12, order 1 <=3/1250=0.0024, order 2 is exact. If a=1, b=0 then the uncorrected leading outer solution x^4 has order-one endpoint defects however small delta is. Adding only local layer terms with uncoupled amplitudes leaves exponentially small boundary errors; the coupled formula eliminates them exactly. This illustrates why a formal outer solution is not a uniform approximation. The result is specific to the positive zeroth-order scalar BVP with fixed endpoints, not a general PDE or fluid-flow guarantee. At delta=0 the original boundary value problem degenerates; do not solve it by dividing by delta.

## Broader operations

In nonlinear or variable coefficient problems use the residual-to-error principle only after proving coercivity, a suitable comparison principle or an inverse bound. In resonant/oscillatory problems include phase error and time horizon; pointwise small amplitude error need not control long-time phase. Distinct epsilon->0 and t->infinity limits require their actual order. For leading integrals a uniform dominating function or localized remainder may support limit exchange; a coalescing saddle/end point can invalidate a fixed-stationary-point expansion. These are prompts for derivations, not executable support of all asymptotic families.
