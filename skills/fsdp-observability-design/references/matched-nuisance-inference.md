# Matched nuisance exposure and exact Lipschitz elimination

FSDP_CONTROL_DEPENDENT_NUISANCE_ESCAPE, 2026-11-28. Optional method, not a mandatory experiment stage. Use when a control-dependent nuisance aliases the target and an independently realizable control can change the target excitation while matching the nuisance input or history. A direct calibrated observation remains preferable when sufficient.

## Construct the exposure before choosing the estimator

Suppose the source-free two-terminal conductance of a fixed linear reciprocal positive network is G. With terminal voltage V and unknown internal current injection f, I_A = G V - h^T f, where h is the source-free unit-terminal-voltage field on the internal nodes. If f can depend on V arbitrarily, G is not generally identified by I_A versus V. For a three-edge equal-conductance path with two internal nodes, h=(2/3,1/3); choose edge conductance 3G and balanced injection (-3n,+3n), giving I_A=GV+n. G=9 or 11 mS and n(V)=(10-G)V-1 mA produce exactly the same terminal response 10V-1 mA for every V and every common parallel reference Q. Both nuisance laws have Lipschitz constant 1 mA/V. Merely adding reference calibration or more readings does not remove this ambiguity.

Find an independent admitted nuisance-input coordinate c such that the controlled exposure is s=V+c, with V still the physical excitation. This is a test-harness intervention on a modeled controller input, not authorization to bypass physical protections or alter an actual system. Require an unchanged target network and a common nuisance law n(s); the realized c must not alter G or introduce another uncontrolled current path. For vector exposure s=M V+N c, seek a feasible contrast satisfying N Delta c=-M Delta V. Membership in the image of N is an algebraic condition, not proof of reachable amplitudes, timing, state, or safe access. Nonlinear exposure maps require an actual feasible pair in one fiber, not just a tangent direction. Matching recorded proxy values does not establish matching exposure or internal state.

With exact s equality and unchanged measurement calibration, use the following three settings: V1 without reference, V2 without reference, V2 with a known parallel conductance Q, all at identical nuisance exposure. A common unknown positive gain a and arbitrary common offset b cancel from

    G = Q * V2/(V2-V1) * (y2-y1)/(y3-y2).

The reference must contribute exactly Q*V2 through the same measurement channel. V2, V2-V1 and the measured reference difference must be nonzero; practical inference needs a separated denominator. An independently known common gain would make two matched readings sufficient. Without that gain, one generic difference gives only one equation involving G and a; special prior bounds can change identifiability. Three settings are a construction, not a universal minimality claim. The earlier coded-coefficient reference handles time-varying gain and additive drift under its own assumptions; the three-setting formula here assumes common gain and offset, not arbitrary temporal drift.

## Exact finite scalar-nuisance theorem

Declared model on a metric space (or a pseudometric with zero-distance states identified):

    y_i = a (G x_i + Q r_i + n(s_i)) + b + e_i,
    a in [a_min,a_max] with 0<a_min<=a_max<infinity,
    G and Q in finite closed supplied intervals,
    |n(s_i)-n(s_j)| <= L d_ij,   |e_i| <= eps_i.

All x_i, r_i, y_i, eps_i, L, and actual distances d_ij are known. G,Q,a,b and the scalar function n are shared across all readings. b and the constant level of n are unrestricted, errors may take any joint value in the product of their stated intervals, and no other shape, magnitude, or physical reachability constraints on n are imposed. No probability law or independent random errors are assumed. Q is a shared scalar, not an independent tolerance per reading. A negative G can be allowed for a general scalar coefficient; require positive target bounds for the electrical application.

Let t=1/a and w_i=t*y_i-G*x_i-Q*r_i. Absorb t*b into n's constant level. There exists a shared n and an error vector fitting the data if and only if, for all pairs i,j,

    |t*(y_i-y_j)-G*(x_i-x_j)-Q*(r_i-r_j)|
        <= L*d_ij + t*(eps_i+eps_j).

Proof: necessity follows by subtraction and the triangle inequality. For sufficiency put l_i=w_i-t*eps_i and u_i=w_i+t*eps_i. The pair constraints say l_j-L*d_ij <= u_i for all i,j. Define m(s)=max_j(l_j-L*d(s,s_j)). It is L-Lipschitz, and at every observed point l_i<=m(s_i)<=u_i, since j=i is present and all other terms obey the upper bound. With b=0, e_i=y_i-(G*x_i+Q*r_i+m(s_i))/t is admissible. This also constructs a global Lipschitz extension in the declared space. Thus the compatible (G,t,Q) form a compact polytope specified by the pair inequalities and box bounds. Projection to G is an attained closed interval if nonempty; an empty polytope is model/data inconsistency, not identification. Optimize G directly, without fitting a nuisance trajectory or dividing independently chosen marginal extremes.

Exactness is relative to this declared scalar nuisance family. If distances are only individual upper bounds, if the true response has additional physical restrictions, or if n is a multichannel vector with coupled constraints, the relaxation can give an outer interval rather than sharpness for the physical model. A compatible relaxation is not proof of feasibility for an unspecified real controller. Independent hard bounds on gain, reference, Lipschitz constant, and realized distances must be established; do not infer them from a few quiet traces. If gain or offset drifts, voltages have shared uncertain coefficients, Q changes with control, errors have restricted joint structure, or n depends separately on V, rederive the appropriate compatible set. Do not treat this helper as a general nonlinear or dynamic solver.

For the equal-three-edge electrical path, every scalar nuisance witness can be realized by a controlled balanced injection (-3n,+3n) under the stated unrestricted controlled-source model, with positive G. Actual source limits, internal voltage limits, target invariance, and controller access still need separate qualification.

## Design theorem: when the best pair is sufficient in the worst case

Assume gain and reference known (normalize gain to 1 and remove the reference term), arbitrary scalar L-Lipschitz nuisance and box-bounded errors, and a target interval [g_lo,g_hi]. For a fixed jointly feasible acquisition schedule with at least one pair of different x, let

    R = min_{i<j: x_i != x_j} (L*d_ij + eps_i+eps_j)/|x_i-x_j|.

Use R=infinity if no pair has different x. The exact worst-case radius of the compatible target interval is min(R,(g_hi-g_lo)/2). Every pair restricts the interval width to twice its ratio; the bound is attained at the record y_i=g_mid*x_i+constant (after removing the reference), because every pair is then centered at g_mid and the sufficiency theorem realizes the entire centered intersection. Consequently, a pair that attains the best ratio over a fixed finite jointly feasible menu is minimax for absolute error; more observations can tighten particular records but cannot uniformly reduce that worst radius in this model. Deterministic adaptive selection over that same fixed menu cannot beat the global best pair in the worst case either: the common centered record for every allowed action induces one history, whose compatible interval has at least the global radius. This does not cover state-changing actions, history-dependent feasibility, unknown common calibration, constrained joint errors or stochastic averaging. If pairs are not jointly feasible, don't optimize independent measurement opportunities as if they were.

For the scalar physical setting s=V+c, |c|<=C, V in an interval of width D>0, uniform physical-unit error eps>0, the smallest exposure mismatch for a physical voltage separation Delta is max(0,Delta-2C). The two-reading worst-case radius before clipping by target bounds is

    R(Delta) = (L*max(0,Delta-2C)+2*eps)/Delta.

If D<=2C, maximize Delta at D. If 0<2C<D and L*C>eps, choose Delta=2C (full nuisance match). Otherwise choose Delta=D; equality gives a plateau above 2C. If C=0, choose D. This is a conditional optimum over the declared continuous feasible pair class, not a claim about the unknown-gain three-reading design. For example D=0.4 V, C=0.1 V, L=1 mA/V, eps=0.02 mA: Delta=0.2 V gives radius 0.2 mS; choosing the full 0.4 V gives radius 0.6 mS. Exact match at 0.4 V requires C>=0.2 V.

## Common-error and finite-exposure precision

In the three-setting reference design, assume s2=s3, |n(s2)-n(s1)|<=L*d, constant common gain a>=a_min, reference Q in [Q_min,Q_max] around Q0, |e_i|<=eps, V2>0 and Delta=V2-V1>0. Set N=(y2-y1)/Delta, D_ref=(y3-y2)/V2, Ghat=Q0*N/D_ref. For 0<=G<=Gmax, |Q-Q0|<=deltaQ, a known positive lower denominator Q_min-2eps/(a_min V2),

    |Ghat-G| <= [Gmax*deltaQ + Q0*L*d/Delta
              + (2eps/a_min)*(Q0/Delta+Gmax/V2)]
             / [Q_min-2eps/(a_min V2)].

This follows from one joint numerator difference, preserving the shared reading y2. With Q0=5, Q in [4.975,5.025] mS, G in [9,11] mS, a in [.9,1.1], eps=.02 mA, Delta=.4 V, V2=1.2 V, L=1 mA/V and d=.02 V, the bound is 1607/5333 mS (0.3013313332). One box corner attains it. A strict half-gap guarantee for a 1 mS distinction requires d<2659/27000 V (about 98.481 mV) under the same remaining assumptions and budget. The bound concerns the declared nominal-reference estimator, not every alternative estimator or all hardware errors.

## Memory and direct-path failure cases

If the nuisance has internal state, equal instantaneous sensor values do not suffice. For x_{k+1}=rho*x_k+(1-rho)*s_k with rho=1/2, initial x0=0, histories (2,0) and (0,2) yield states 1/2 and 1 although the next current input may be identical. With nuisance n=x in mA, G=10 mS, V1=.8,V2=1.2 V, this produces the false difference estimate 11.25 mS. For an admitted contracting update satisfying ||F(x,s)-F(x',s')||<=rho||x-x'||+B||s-s'||, and an output law with sensitivities Lx,Ls, the residual bound after k updates is

    |n_k-n'_k| <= Lx*(rho^k*delta0 + B*sum_{j=0}^{k-1}rho^(k-1-j)||s_j-s'_j||)
                + Ls*||s_k-s'_k||.

Match actual initial states and complete causal inputs, or independently bound their mismatch; include delay, switch transients and other state-driving inputs. A finite-history bound may supply an outer nuisance-distance contract; do not pretend it proves exact arbitrary Lipschitz realizability for the particular state machine. An additional unmediated term eta*V is indistinguishable from G even under perfect s matching. With |eta|<=E, a bound on the identified G+eta broadens by E (intersect with admitted G bounds); with no bound, the original target can remain unidentifiable. A change of observed signal alone is not an exclusion restriction. Qualify control separation in a benign test harness, e.g. independently meter injection or compare a known bypass state; a few consistent checks cannot prove universal absence of a bypass.

Related ideas: the McShane-Whitney real-valued Lipschitz extension theorem, reviewed by Valentin Gutev, *On real-valued functions of Lipschitz type*, Expositiones Mathematicae 43(5), 125701 (2025), https://doi.org/10.1016/j.exmath.2025.125701. Matching a causally intervened mediator, as opposed to conditioning on a recorded proxy, is conceptually related to controlled direct effects: https://pmc.ncbi.nlm.nih.gov/articles/PMC8496983/. The result here is a scoped construction combining controlled exposure, shared calibration and a sharp finite-record interval. Neither source establishes novelty of the combination or empirical performance.

## Optional finite helper

Run `python -B scripts/matched_nuisance.py examples/matched-nuisance.json`. The standard-library helper solves only the exact declared scalar model above for 1-8 readings and finite rational bounds; all JSON numeric data are integers or rational/decimal strings (no binary floats). Input keys: `target_bounds`, `gain_bounds`, `reference_bounds` each [lower,upper]; `lipschitz`; `records` each exactly `x`, `r`, `y`, `error` (nonnegative absolute error in indicated units); `distances` a symmetric nonnegative square pseudometric with zero diagonal and triangle inequality. Entries follow record order. Do not use independently supplied uncertain upper distances as a claim of exact physical compatibility. Gain lower bound must be positive. `COMPATIBLE` includes exact interval endpoints and complete lower/upper witnesses (one offset convention b=0, since the unrestricted nuisance absorbs it); `INCONSISTENT` denotes empty feasible polytope. Invalid input exits 2, not an inference result. The solver enumerates active triples in a compact 3D polytope after clearing rational denominators, checks all inequalities with integers, and reconstructs endpoint nuisance and error values. No physical calibration, controller admission, automatic drift correction, dynamic fitting or large-scale optimization is implemented. See the example and tests. Research comparisons to a separate full-space numerical LP and exact circuit witnesses are local computational checks, not independent model trials or field data.
