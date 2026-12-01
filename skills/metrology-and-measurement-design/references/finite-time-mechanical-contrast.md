# Finite-time mechanical contrast under inertia, damping and support dynamics

## Scope

Identify changes in specified local tangent coefficients, not arbitrary damage, load capacity or failure cause. Fixed coordinates and reciprocal linear time-invariant response within each configuration; positive admissible mechanical models. A changing relative inertia coefficient is an ideal inerter mode, not necessarily a point mass. Allow different baseline initial states and unknown loads across epochs. Within each paired probe and blank (or opposite probe), require identical initial full state and same realized background load history, including hidden support states, or an independently justified bound on the differential-response error. With linear superposition this gives causal zero-increment responses without equilibrium or knowledge of the background. A force dependent on the probe, changing tangent stiffness, moving supports, or nonlinear contacts is not automatically canceled.

## 1. Causal mixed-epoch reciprocal identity

Let Z_s(z)=K_s+z C_s+z^2 M_s, or the effective symmetric dynamic impedance after eliminating hidden support states, and admit

    Z_1-Z_0 = theta(z)*a*a^T + U*D(z)*U^T,
    theta(z)=dk+z*dc+z^2*dm.

The local deformation mode a and support modes U are fixed. D(z) may contain unknown causal linear support memory, e.g. Maxwell elements or a hidden attached mass; no rate/cap bound is needed for the exact algebra. Require that the eliminated support ports are the only coupling to changed hidden states, and that a well-posed zero-increment causal response exists. Define transfer responses H_s=P^T Z_s^-1 P, v_s=P^T Z_s^-1 a, W_s=U^T Z_s^-1 P. By the reciprocal inverse identity,

    H_0-H_1 = theta v_0 v_1^T + W_0^T D W_1.

Do not substitute a finite truncated Laplace transform as though it were the exact transfer function. Instead collect the actual response traces to a common known causal force waveform f(t) on each probe port. Below H, v and W mean those time-domain traces, i.e. transforms include the common factor F(z). Multiply the transfer identity by F^2. For one support mode, two probe columns, and one chosen changed-epoch column q (can be column 1), define

    D_i(t)=H_0[i,q](t)-H_1[i,q](t),
    X=(w2*v01-w1*v02)*v1q,
    Y=f*(w2*D1-w1*D2),
    Y=dk X+dc X'+dm X''.

All stars denote causal time convolution. Here w_i=W_0[1,i] and v0i is local extension under baseline probe i. For finite displacement response under bounded excitation, X(0)=X'(0)=0, so the transform derivatives have no boundary terms (or interpret as causal distributional derivatives with no unmodeled impulses). The support term cancels by commutativity of convolution, on the entire observed aperture. In particular the calculation needs neither future response nor endpoint internal force. Physical support motion need not vanish. A known common force waveform must be calibrated and time aligned; different applied forces cannot silently be treated as equal. This is an exact identity on true traces, not multiplication of noisy records as if they were exact.

For r independent support modes, r+1 probe columns suffice for a cofactor candidate: choose p_j(z)=(-1)^(j+1) times the determinant of W_0 with column j removed (use actual pulse-response transforms). Then W_0 p=0. Replace w2,-w1 by these causal convolution minors. Existence of a nonzero informative cofactor requires rank and nonzero target contraction over the transfer-function field. Rank deficiency, blind local mode, or support subspace containing a can defeat the design. Additional convolution order can reduce practical early-time sensitivity. The bundled helper implements one support and two probes only.

## 2. Weak moment recovery and certified error

Choose test functions psi_j supported in subintervals of [0,T], with psi and psi' zero at both ends. Integrate by parts:

    b_j = integral Y psi_j,
    A_j = [integral X psi_j, -integral X psi_j', integral X psi_j''],
    A theta = b.

The derivatives fall on known weights, not data. If X is nonzero analytic on (0,T), extends with X(0)=X'(0)=0 and is smooth enough, the three columns X,X',X'' are independent on (0,T): any nontrivial constant-coefficient relation would force zero by uniqueness of a homogeneous ODE of order at most two. Thus some test functions yield rank 3, but not every three weights and not a guaranteed noise margin. Finite rational LTI mechanics gives analytic step response for t>0. If there is latency or a flat zero segment, use actual rank rather than assuming this analytic argument applies.

Use polynomial surrogates p_i(x) on x=t/T with independently admitted uniform errors eps_i covering raw readout, time alignment, interpolation, initial/background mismatch, calibration and numerical approximation over the whole aperture. A sample-only tolerance is not a continuous bound. For an n-fold convolution at t<=T, a sound absolute error is

    E <= T^(n-1)/(n-1)! * [product_i (||p_i||_inf+eps_i)-product_i ||p_i||_inf].

Use Bernstein coefficient convex-hull bounds for the suprema; sum the errors of the two triple products in X and Y, including both epoch errors in D_i. This deliberately preserves validity for shared errors, but not their sharpness. No cap on D(z) is required: first derive the identity for true traces, then bound errors of the constructed quantities X,Y directly, instead of claiming an estimated filter annihilates the true support exactly.

For a subinterval [l,r] of normalized time, L=r-l, use psi(x)=30 u^2(1-u)^2 with u=(x-l)/L; extend by zero. Its normalized L1 norm is L, first derivative L1 is 15/4, second derivative L1 is 40/(sqrt(3)*L)<24/L. Integrate in normalized time and divide derivatives by T and T^2. From ex,ey obtain componentwise bounds |A-Ahat|<=E, |b-bhat|<=e. With Ahat invertible define

    theta_hat=Ahat^-1 bhat,
    B=|Ahat^-1| E,
    c=|Ahat^-1|(e+E |theta_hat|).

If a positive scale vector d satisfies B d<d elementwise, then rho(B)<1, and every compatible theta obeys

    |theta-theta_hat| <= (I-B)^-1 c.

Proof: subtract the equations, take absolute values to obtain r<=c+B r; nonnegative Neumann series gives the bound. This is a conditional outer interval, not proof of physical compatibility and not generally sharp. Failure of rank or this sufficient perturbation test is inconclusive, not a global impossibility result. Known parameter scales are used for the stability certificate, not imposed priors. For correlated error, sharper primitive-error operators may help.

## 3. Remote-only dynamic reference, independent epoch filtering

When conjugate support force/readout is accessible but local deformation is not measured, use the previous virtual clamp at the dynamic impedance level. For each epoch and reference q in {0,q1,q2} the transfer matrix on [f,U] has a Schur complement h_c(q,z). For independent support modes and invertible blocks this equals the response on ker(U^T), also with support-only changes at each reference setting. Add a realized memoryless q*a*a^T, unchanged local mode and all other constrained physics. Sherman-Morrison on the constrained dynamic operator gives h_c(0)-h_c(q)=q v^2/(1+q h), with h local constrained dynamic compliance. It follows that kappa(z)=1/h(z) and kappa_1-kappa_0=theta(z). For readouts y_q=g_s(z) h_c(q)+b_s(z), with common nonzero g_s and offset b_s over each epoch's reference triplet (they may differ by epoch and frequency), use

    R_i=y_0-y_qi,
    N=q1*q2*(R_2-R_1), D=q2*R_1-q1*R_2,
    kappa=N/D.

Two distinct nonzero frequencies (when frequency-response values are actually admitted) give dm=[Re(theta(i*w1))-Re(theta(i*w2))]/(w2^2-w1^2), dk=Re(theta(i*w1))+w1^2 dm, dc=Im(theta(i*w1))/w1 (also check second value). Three distinct real shifts similarly suffice. These are transfer-value formulas, not an assertion that a short DFT equals the transfer function. A single harmonic frequency aliases dk and dm; positive physical witnesses exist by increasing both by dk=w^2 dm. A single reference value with unknown scale/offset is not generally enough; preserve the static reference ambiguity.

A causal finite-time construction avoids all transfer divisions. Let E_q=det(support block of measured pulse-response matrix), d_q=det(full measured matrix); if no support use E_q=1 in transfer algebra (delta distribution in time). Then y_q=d_q/E_q (include any admitted common scalar additive term by adding b_s E_q to d_q). The common force pulse and remote calibration filter are absorbed in g_s; invertible support-only row/column transforms cancel. Define at each epoch

    R1t = d_0 E_1 E_2 - d_1 E_0 E_2,
    R2t = d_0 E_1 E_2 - d_2 E_0 E_1,
    Nt = q1 q2 (R2t-R1t), Dt = q2 R1t-q1 R2t.
    Yref=Nt_1 Dt_0 - Nt_0 Dt_1,
    Xref=Dt_0 Dt_1.

Then Yref=theta(z) Xref exactly wherever the nonzero denominators exist, hence as a rational-function identity and causal time-domain identity. Products/determinants become convolutions, so the same weak-moment operation works if Xref is informative. No physical inverse filter or infinite future is required. The method allows unknown linear common remote filtering within each reference triplet and differing filters between epochs, not arbitrary sensor-specific drift or probe-dependent loads. Raw additive matrix offsets/mixing across remote and support channels do not automatically cancel. The reference must realize exactly q on mode a in all conditions; added attachment mass/damping or changing preload invalidates the model unless accounted for.

Early-time limitation: for one support, step force, bounded nonzero gains at high z and strictly proper displacement transfer with positive mass, E_q=O(z^-3), scalar reference difference O(z^-5), curvature D=O(z^-7) under a pure stiffness reference. Thus Dt=O(z^-16), Xref=O(z^-32); in regular analytic step-response models Xref starts no earlier than t^31. It may start even later with remote coupling. This is why the remote reference proof is not a claim of a viable short-window instrument. The finite-error helper implements the shorter measured-local route only, not the remote determinant route. Choose the access-distinct routes; do not require remote reference when directly calibrated local motion suffices.

## 4. Preload and attribution limits

If a geometric stiffness or other unmodeled contribution equals eta*a*a^T, only dk+eta is identified, even with exact full dynamic response. Material change is not determined from total tangent coefficients. If an independent physical law gives kappa_s(0,L)=b+k_material,s+gamma_s L with common b, and actual absolute load L can be changed to two known levels in each epoch while preserving the remaining tangent law, extrapolate the intercept [L2*kappa_s(L1)-L1*kappa_s(L2)]/(L2-L1); subtract intercepts. This removes unknown epoch-specific slopes gamma_s. The stated affine law, common b and actual load values must be independently supported. Unknown load zero aliases intercept (10+2L and 8+2(L+1)); two command values alone are not enough. If load response changes with probes, background subtraction may fail. A moving support subspace or changing local deformation mode also invalidates the original factorization. No damage cause, structural safety or physical performance claim.

## 5. Optional exact helper and reproduced example

`python -B scripts/dynamic_contrast.py examples/dynamic-contrast-moments.json` accepts exact rational strings/integers, mode `moments`, T, three normalized windows, positive scale vector, A,b,E,e. Returns CONDITIONAL_OUTER or UNRESOLVED_RANK/UNRESOLVED_PERTURBATION. For mode `traces`, provide the same T/windows/scale and `traces` keys force,w1,w2,v01,v02,v1q,h01q,h02q,h11q,h12q, each with `coefficients` (ascending powers of t/T, degree <=240) and `radius`. Use an actual bound on continuous traces; the tool does not fit or validate surrogate traces, certify quadrature from sparse raw data, or qualify sensors. Error inputs are absolute hard bounds, not standard uncertainties. Estimates when unresolved are diagnostic only. Fractions and outer bounds, not floating point, implement the calculation. If exact output fractions exceed safe text size, the CLI rounds estimates to nearest and expands their radii and bounds outward; the internal calculation stays exact. See the project reproduction for independent rational series generation and numerical ODE checks; it is not bundled as a general simulation tool.

Synthetic five-DOF model (SI): ground springs 8,5 at nodes 0,4; links 0-1=10,1-2=12,2-3=15,3-4=9,0-3=5,1-4=4 N/m; link damping 0.4,0.6,0.3,0.5,0.2,0.1 Ns/m; ground damping 0.6,0.1,0.1,0.1,0.5; masses 1,1.3,0.9,1.1,1.2 kg. Target mode e1-e2, probes e1,e3, changed support e0. Target changes (-3 N/m,+0.35 Ns/m,+0.18 kg in the relative inertia mode); support changes (-4,+1.3,+0.7). Force step 1 N. Exact Taylor polynomials with rigorously bounded tails/rounding plus assumed 1e-7 m uniform trace error give at 4 s intervals approximately [-3.020634,-2.979366], [0.323808,0.376192], [0.166643,0.193357]. At 1 s the test refuses; at 2 s damping sign unresolved, at 3 s all signs resolved for 1e-7 m. With 1e-6 m at 4 s, all signs remain resolved, but wider. This is a synthetic nominal-data certificate, not observed precision. The large displacement under 1 N is an ideal linear-model witness, not a qualified specimen. Scale force and trace errors together if choosing a smaller excitation. Numerical matched-load checks also include a positive hidden attached mass-spring-damper with changing parameters. Do not use its floating-point quadrature as a hard uncertainty certificate.

## Research relationship

Dynamic reciprocity and convolved virtual action are established mathematics (Dargush, 2023, DOI 10.1016/j.ijmecsci.2023.108263). Frequency-adapted virtual fields identify dynamic forces/parameters (Madinier et al., 2024, Journal of Sound and Vibration 573, article 118220; https://www.sciencedirect.com/science/article/abs/pii/S0022460X23006697). Structural time-domain identification and weak forms are established. The present scoped construction combines cross-epoch response-generated causal cofactors, finite-time weak extraction and exact trace-error propagation, with a separate remote reference route. No exhaustive prior-art search, global priority, field result, or causal model-creativity uplift is claimed.
