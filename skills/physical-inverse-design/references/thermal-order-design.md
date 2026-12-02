# Exact layer-order design for transmitted thermal first moments

## Operation and model admission

Use `RESISTANCE-COORDINATE-REARRANGEMENT-001` when the inventory of a planar slab is fixed but its spatial arrangement may change a transient objective. This reference adds an attainable design construction and an exact optimizer for **indivisible** layer permutations to Physical Inverse Design. The objective is the first moment of the DC-normalized transmitted heat-flux response, not steady insulation, a finite-time maximum, a sinusoidal response, or a full-transient order. Select a different model if the actual target differs.

Admit positive, temperature-independent layer conductivity `kappa`, volumetric heat capacity `c`, physical thickness `h`, constant cross-sectional area normalized to one, ideal interfaces, one-dimensional linear conduction, no internal sources, zero initial incremental temperature, prescribed left boundary temperature and zero incremental temperature at the right boundary. Measure outward transmitted heat flux at the right. No contact resistance, surface impedance, losses, or changing material properties. The declared inventory fixes physical thickness, areal heat capacity and steady areal thermal resistance. If cutting, reordering, or joining pieces changes properties or contacts, the same-inventory premise must be requalified.

## Exact coordinate and target

Define resistance coordinate `r=integral dx/kappa`, total `R=sum h_i/kappa_i`, lengths `ell_i=h_i/kappa_i`, and `w_i=kappa_i*c_i`. The transformed equation is `w theta_t=theta_rr`, with continuous temperature and resistance-coordinate derivative across ideal interfaces. Areal capacity is `sum w_i*ell_i=sum c_i*h_i`. In consistent SI units R is in m^2 K/W, c in J/(m^3 K), and the delay below is in seconds. Do not rank materials by heat capacity alone, or mistake physical thickness fraction for resistance-length fraction.

Let `u''=s*w*u, u(0)=0, u'(0)=1`. Unit determinant of the transfer matrix gives the normalized transmitted response `F(s)=R/u(R,s)`. Differentiating the Volterra relation `u(r,s)=r+s*integral_0^r (r-t)*w(t)*u(t,s)dt` yields the exact mean delay:

    tau = -F'(0) = integral_0^R w(r)*g(r) dr,
    g(r) = r*(R-r)/R,
    J(r) = r*r/2 - r*r*r/(3*R).

The impulse response is nonnegative and stable in this grounded heat model, justifying the first moment interpretation. A uniform layer has delay `w*R^2/6`. For each ordered layer occupying resistance interval [x,x+ell], its contribution is `w*(J(x+ell)-J(x))`.

## Two different admissible design families

1. **Free splitting and reordering.** The kernel increases toward R/2 and decreases toward the ends. With a fixed inventory of positive material levels, choose nested superlevel sets of w to maximize or minimize their kernel integrals. An exchange of equal-length regions with larger kernel values inside the desired upper level set improves the maximizing objective; the opposite exchange improves the minimizing objective. The extreme profiles are obtained by symmetric arrangements: for maximum delay, w increases from either boundary toward the center; for minimum delay, w decreases inward. Split every layer except the final center layer into two equal halves; order by w in the left half and reflect the pieces in the right half. Equal w permits ties. This is a finite witness in the **ideal splittable** class, not proof of fabrication feasibility. For two levels `wH>wL`, high-material resistance fraction `f` and total R, the extrema are

    tau_min = R^2*(wL/6+(wH-wL)*f^2*(3-f)/12)
    tau_max = R^2*(wL/6+(wH-wL)*f*(3-f^2)/12).

2. **Indivisible layers, unrestricted permutations.** Keep each layer's physical thickness and properties intact. The splittable extrema are sound relaxation bounds, but need not be attained. A subset S of pieces occupies total resistance length `r_S=sum_(i in S) ell_i` regardless of their internal order. If i is the last piece of S, the last contribution depends only on S and i, not on the ordering of the prefix. Thus the exact recurrence for the best prefix on [0,r_S], using the **full** R of the original inventory, is

    V_min(empty)=V_max(empty)=0
    V_min(S)=min_(i in S) [V_min(S\\{i})+w_i*(J(r_S)-J(r_S-ell_i))]
    V_max(S)=max_(i in S) [V_max(S\\{i})+w_i*(J(r_S)-J(r_S-ell_i))].

Induction over the number of layers proves optimality over all permutations; every permutation ends with one allowed layer and every transition appends an actual intact layer to a feasible prefix. Store a minimizing and maximizing predecessor to recover a witness for each optimum. State count 2^n (including empty), transition count n*2^(n-1), and O(n*2^n) arithmetic operations. These are counts, not a measured speedup. Exact rational/integer arithmetic avoids a numerical tolerance on the optimum. Reversal has equal moment by symmetry of g. Do not claim unique order, all optimal orders, or that every value between discrete extrema is attained.

For a lower delay threshold, compare it with the attained maximum; a threshold greater than that maximum is infeasible in the declared class. For an upper threshold use the attained minimum. A two-sided target interval lying between the extrema does NOT establish a feasible discrete order without a further witness. When precedence, fixed outer faces, forbidden neighbors, maximum interfaces, uncertain properties, material cuts, or contact impedance constrain the design, this unrestricted-permutation recurrence may require a different state and objective; use the result only as a relaxation where the embedding is justified. Do not impose these assumptions on unrelated physical inverse design tasks.

## Do not promote one moment into universal transient optimality

The source also establishes a simultaneous positive-real Laplace ordering within the two-material at-most-three-layer family, not arbitrary layer counts. For R=1, wL=1, wH=9, equal resistance inventory, compare the two symmetric arrangements A=L(1/4),H(1/2),L(1/4) and B=L(1/8),H(1/4),L(1/4),H(1/4),L(1/8), where parentheses are resistance lengths. A uniquely maximizes the mean delay among freely splittable profiles, with tau_A=13/12 versus tau_B=43/48. But `F_A/F_B=1-3s/16+O(s^2)` near zero, while its limit as s tends to positive infinity is 4/3. The Laplace ordering reverses. The admitted corollary is that no single profile minimizes F for all real s>0 in this particular inventory class; the two normalized step responses also cross at least once at positive time. See the source report for the transfer-matrix proof. This is not a theorem about every inventory, the frequency-axis magnitude, the impulse response at every time, crossing uniqueness, or real fabricated interfaces. If a finite pulse, time-to-threshold, or full-frequency requirement is the objective, compute or bound that response under the appropriate model. The helper intentionally does not certify it.

## Executable interface

From the Skill root:

    python -B scripts/thermal_order.py examples/thermal_order_inventory.json
    python -B -m unittest discover -s tests -v

Supply JSON with exactly one key `layers`, a list of 1..14 objects with unique nonblank `id` (max 80 chars), positive `thickness`, `conductivity`, `volumetric_heat_capacity`. Use consistent units and exact integers or rational/decimal strings, numerator at most 10^16 and denominator at most 10^10 after reduction; bounded literal format (no exponents, floating JSON numbers or bool). The helper reads at most 128 KiB of JSON, rejects duplicate keys, invalid constants and unexpected fields. It does not infer unknown material laws, units or contact conditions. Use explicit calculations or another justified method for larger inventories, never label the tool limit infeasibility.

Returns `EXACT_DECLARED_OPTIMA`, inventory (R, areal capacity, thickness), delay and layer segments for the input order, both indivisible extrema, both ideal splittable extrema, and two nonnegative splitting gaps. Each segment identifies its original layer ID, physical thickness, resistance-coordinate endpoints and w. Output quantities are exact rational strings. DP rescales rational lengths and w by common denominators to integer costs; reconstructs the orders and recomputes their moments with the original rational formula. Output contains scope and explicit false flags for full-response ordering and physical realization. Invalid inputs exit 2; a failed internal invariant exits 3. No network, file writes, installation, CAD or experiment execution. Preserve existing `inverse_design.py` and `robust_tie.py` for their respective static models.

## Worked application on a fresh five-layer inventory

See `examples/thermal_order_inventory.json`. All quantities use one consistent system of normalized units, not measured materials. R=1, areal heat capacity=53/10, physical thickness=19/10. Original order A,B,C,D,E has tau=1469/1500. The exact indivisible range of extrema is [451/750,1649/1500]; one maximizing order is E,D,C,A,B. For ideal splitting the extrema are [271/480,107/96]. A target tau>=11/10 is impossible with the five intact layers (1649/1500<11/10) and attainable in the ideal splittable class (107/96>11/10). The maximum splitting gap is 61/4000. Both families use the identical inventory. This demonstrates why a relaxed material layout is not evidence of a manufacturable intact-layer solution. The new tests compare all 11,826 permutations of 14 generated small inventories with an independently implemented exact Simpson integration of the quadratic kernel, and compare 200 constructed order moments with transfer-matrix Taylor derivatives. They also check threshold witnesses, reversal, inventory preservation, split bounds, invalid inputs and the supported size limit. These are scoped synthetic computations and do not establish causal model-method improvement.

## Source and evidence boundary

Source: `FSDP-THERMAL-LAYER-ORDER-001`, 2026-11-29, original `RESEARCH_RESULT_EN.md` SHA-256 `44781c39e44755922ba607640404c9b6e774f309ca9cef55f66359023bdf057b`; original `check.py` SHA-256 `56f183aefccf0b8d792b173af4121094494fb6914a2b87d8bbb48aa84c1723ec`; original `results.json` SHA-256 `7777436f7e8081993712669609fdee5e60130d243c45a9d1f972547805ab2b52`. Source report and owner-supplied `CURRENT_STATE_AND_OPERATION_CUE(3).md` inspected; hash identities checked. Source replay is reported in the latter record, not repeated in TRANSFER-003. The new subset DP and tests are local operational transfer to a restricted design family; no reopening of the source study, global novelty claim or physical validation. Use this existing owner for actual material realization; preserve FSDP Creativity First's general optional proof pattern, and route measurement or field qualification only for a distinct remaining task.
