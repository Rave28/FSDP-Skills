# Local separator certificates for a hidden positive-path contribution

## When local information replaces a global hidden-state bound

Let an admitted observation split as t(s)=g+F(s), where g>=0 is a preserved direct target and F is a sum of nonnegative indirect-path contributions. Seek a set J met by every nonzero indirect path (or walk) connecting the accessible ports, excluding the direct edge. Certify a local attenuation factor on J; if all other factors are nonincreasing and the path contributions cannot cancel, a uniform pathwise bound gives an aggregate bound regardless of the number of paths or unbounded dynamics away from J. Do not infer a separator from apparent geometry, a fitted topology, or a positive test alone. Prove the graph/path support or obtain a defensible independent structural admission. If there may be an unguarded bypass, include it as an extra nuisance or report the certificate unresolved.

## Exact example: lumped linear passive reciprocal thermal network

Eliminate hidden nodes H by a Schur complement. Let C_H be positive diagonal, K_HH the hidden conductance matrix, L=C_H^-1/2 K_HH C_H^-1/2, and V_A,V_B nonnegative normalized port couplings. Then t(s)=g_AB+V_A^T(sI+L)^-1 V_B for s>0. For s=0 require the relevant grounded matrices to be nonsingular positive definite. Write sI+L=D_s-W where D_s=diag(s+lambda_i), lambda_i=K_ii/C_i, and W>=0 is the negated off-diagonal part. Since D_s^-1/2 W D_s^-1/2 is symmetric nonnegative and I minus it is positive definite, its spectral radius is below one. The inverse has a convergent nonnegative walk expansion. Each term has fixed nonnegative numerator and one denominator (s+lambda_i) per hidden-node visit. The cutset J separates the indirect paths if every positive walk from support(V_A) to support(V_B) hits J.

If lambda_i<=Lambda for i in J, every walk has at least m visits to J (m>=1), and 0<s1<s2, then each nonzero term at s1 is at least R times its value at s2, where R=((s2+Lambda)/(s1+Lambda))^m. Other nodes need no upper rate bound. Therefore

    max(0, (R*t(s2)-t(s1))/(R-1)) <= g_AB <= t(s2).

With measured outer intervals [l_i,u_i], the lower bound is max(0,(R*l2-u1)/(R-1)) and upper min(u1,u2); if the admissible class is empty or assumptions are contradicted, do not assert identification. A broad or overlapping interval does not prove ambiguity. The bound concerns an edge of the admitted lumped model, not microscopic geometric contact.

## Controlled guard attenuation at a single shift

When a separator J is physically accessible, add only a known nonnegative diagonal shunt z_i at each guard node. In the unnormalized hidden inverse, the local denominator is D_i=K_ii+s*C_i. If independently D_i<=M and z_i>=z_min>0 for all guards, each guard visit attenuates its walk factor by at most rho=M/(M+z_min). Other factors are unchanged. For m mandatory guard visits, let r=rho^m. Write t_0=g+F_0 and t_L=g+F_L. Then 0<=F_L<=r F_0, so

    max(0,(t_L-r*t_0)/(1-r)) <= g <= t_L.

Use l_L and u_0 in the lower bound and min(u_0,u_L) in the upper bound. Keep uncertainty in M and z_min conservative. This remains valid at grounded equilibrium s=0; no heat capacities enter that certificate. However a balanced-drive experiment with floating reference masses has zero DC effective excitation: use independently characterized reference loss to a bath or a lawful independent excitation. Pass the measurement/calibration subproblem to Metrology and Measurement Design, rather than assuming access or resolving a sensor's transfer here. An equilibrium guarantee is not a finite-settling-time guarantee. Guard loading adds real experimental opportunities; do not compare it as unchanged hardware. Preserve the target and all off-diagonal couplings and other relevant coefficients across settings.

The independent guard bound could come from an inspectable contact inventory with certified upper total incident conductance/loss and lower heat capacity for the rate version. Another conditional static calibration is to hold a guard at known positive temperature deviation T_G with every contact endpoint and bath at deviation <= gamma*T_G, gamma<1, and measure net steady input P_G. The outgoing flux law gives K_GG <= P_G/((1-gamma)*T_G). This needs actual boundary control or independently verified endpoint limits, complete contacts and preserved configuration; observing only the guard does not certify those conditions. At s>0 also bound s*C_G for shunt attenuation. A reference fixture transfers a bound only if the relevant contacts, capacities, and model scope transfer to the tested assembly. Do not estimate a uniform hidden-rate bound from observed bandwidth or an unverified fitted model.

## Failure cases and evidence

If an indirect path bypasses J, it can mimic g: two edges 2g through an unguarded mass of capacity epsilon with no bath loss converge to a direct g edge's boundary transfer on any bounded positive-shift interval as epsilon->0. A calibrated unrelated slow node cannot exclude this rival. If path weights can be signed, active, nonreciprocal or nonlinear, rederive a suitable positive expansion and cross-setting relation; this example does not cover them. An ideal isothermal clamp can remove mediated response crossing J, but finite shunt performance must be bounded, and clamp-induced changes to the target invalidate the argument. A local certificate can be much easier than global reconstruction without being automatically physically feasible.

FSDP CCEI-003 (2026-11-27) constructed the proof and checked 240 random positive-shift graphs with a known separator, including much faster hidden nodes elsewhere, and 160 grounded static graphs. A bypass control invalidated the local-rate inference when the separator assumption was removed. This is analytical and synthetic evidence only, not physical calibration or measured GPT performance. The finite and adaptive helper contracts remain unchanged. For routine adequate direct inferences do not require this procedure.
