# Resistive interfaces and a computable primal-dual certificate

For a fixed scalar 1-D steady problem on physical cells with positive constant k and constant signed source f, set q=-k u', q'=f. At each interface assume no interfacial storage or source, so q is continuous and the constitutive contact law is j=u_left-u_right=r q, with declared finite r>=0. Positive r permits a jump; zero r imposes continuity. Never infer r or this law from a temperature/displacement jump alone. Units must make r q a field difference and the contact quadratic term commensurate with the bulk functional (e.g. a per-unit-area thermal model).

## Exact solution without smearing the interface

The cell transfer is q_out=q_in+f L, u_out=u_in-(q_in L+f L^2/2)/k. At a contact, advance the trace by u_right=u_left-r q with no change to q or physical coordinate. For each r>0 an algebraic, zero-source, unit-k virtual segment of length r gives the same boundary response. The minimum bulk energy of that segment for fixed traces is j^2/(2r), attained by its affine interpolant. Eliminating that segment gives exactly the physical broken-space energy; the artificial length is not physical thickness, capacity, storage, or wave travel. For r=0 use the same trace rather than divide by zero. The existing continuous field solver can solve this augmented algebraic problem, including the independent conforming P1 assembly. Restrict the result back to physical cells and remove all artificial coordinates. P1 is exact at both traces on the stated cell-aligned constant-coefficient/source mesh. The physical interpolation energy gap remains sum(f_i^2 L_i^3/(24 k_i)); the interface terms have no error for the exact-trace interpolant. This is not generic FEM exactness.

For two unit lengths with k=1, endpoint values 1,0 and no sources, contact resistance 3 gives q=1/5 and traces (1,4/5),(1/5,0). Omitting r would give q=1/2. Forcing an affine trial to share the value 1/2 across the interface is admissible for r>0 but not a solution of its law.

## Independent certificate on a broken trial and equilibrated flux

Use the physical functional J(v)=sum_i integral[k_i (v')^2/2 - f_i v]+sum_{r>0}j(v)^2/(2r)+sum_N(h v^2/2-g v). Essential boundary values are fixed; traces must agree where r=0. Natural data follow the original sign convention tau_L=q(0), tau_R=-q(L), tau+h u=g. Natural Robin conditions with h>0 are not essential constraints on trial values. Pure natural h=0 requires the dual traction tau=g. Compatible pure Neumann data have an additive gauge; no absolute field value is certified without a reference.

Choose any equilibrated flux p with p'=f in each cell, continuous across the contacts, and satisfying every h=0 natural boundary. Write t=(p(0),-p(L)), the corresponding outward variational tractions. Define the complementary lower bound

    D(p)=sum_D t u_D - sum_i integral[p^2/(2k_i)]
         -sum_{r>0} r p_interface^2/2 -sum_{N,h>0}(g-t)^2/(2h).

Integration by parts (each physical cell separately) and completion of squares give the identity

    J(v)-D(p) = sum_i integral[k_i (v'+p/k_i)^2/2]
                +sum_{r>0}(j(v)-r p_interface)^2/(2r)
                +sum_{N,h>0}(h v-g+t)^2/(2h).

The terms are nonnegative, hence D(p)<=J(u)<=J(v). For the exact field and flux all squares vanish. Also J(v)-J(u)=a(v-u,v-u)/2, where a includes the bulk, contact and Robin quadratic terms; this follows by stationarity on the broken admissible space. Therefore 2(J(v)-D(p)) bounds the squared energy seminorm of the trial error. In the pure Neumann case the seminorm ignores constants. This is a mathematical certificate with explicitly admitted constitutive law, not a bound on every pointwise output, a measured thermal resistance, a stored energy or a physical safety claim.

For the two-cell example and continuous trial above, J(v)=1/4, exact J(u)=1/10, exact-flux dual D(q)=1/10, and gap=3/20. The interface residual contributes 3/50 and the bulk residual contributes 9/100. Suppressing the interface term would understate the error. An equilibrated but nonconstitutive flux p=0 still gives valid lower bound 0, illustrating that equilibrium alone does not certify the field.

## Bounded executable contract

Run `python -B scripts/contact_field.py examples/contact.json`. Input: `lengths`, `conductivity`, `source`, `contact_resistance` (n-1 values), `left`, `right` in the original field format. No `mode` key. At most 24 physical plus positive-resistance virtual cells combined; exact integer/rational/decimal strings in the original parser format. Optional `trial_traces` supplies one [left,right] pair per physical cell for a broken affine trial (default exact-trace P1 interpolant). Optional `equilibrated_q0` supplies the left flux; the helper derives the rest from balance (default exact flux). Enforce essential boundary and zero-resistance continuity; reject fluxes inconsistent with pure natural boundary data. Incompatible Neumann data return the original contradiction. Exact rational output includes physical coordinates, traces and polynomial coefficients, continuous flux, jumps, exact functional, upper/lower certificates and the three gap terms. Independently compare with the direct resistance transfer for adverse boundary/parameter cases. Preserve the original field/wave operation. Do not use for nonlinear contact, interfacial storage, unknown coefficient inference, general multidimensional geometry, singular interfaces beyond this finite r model, wave impedance, or a certified manufactured system.
