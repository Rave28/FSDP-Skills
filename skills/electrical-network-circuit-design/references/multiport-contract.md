# Exact coupled loading and aggregate power certificate

## Model and signs

Use the same declared linear reciprocal passive RLC network, fixed node potentials, independent current injections and RMS phasors as `circuit-contract.md`. At DC the capacitors are open and unsupported ideal inductive shorts must be reduced by justified node identification. Suppress independent sources for impedance excitations; preserve fixed zero-potential constraints. Require a unique open-circuit nodal solution. At a fixed frequency, an ideal passive scalar load is a nonzero impedance with nonnegative real part (at DC positive real); `null` is an open port. These constraints do not model broadband devices, short-circuit loads, dependent sources, nonlinear limits or energized-hardware safety. The port order and orientation are material. Reversed or repeated ports are allowed, but may make the dissipation form singular.

## Construct and certify

Let `B` have columns `e_a-e_b` for the ordered port pairs. Let `v0` be the full open-network solution, and let the columns of `U` be full node voltages from injecting the corresponding unit current while all independent source values are suppressed. The source-suppressed network has symmetric nodal admittance; restriction to the free nodes preserves symmetry. Reciprocity gives `Z = B^T U = Z^T`. For currents `i` delivered **to** the external loads from their first to second endpoint:

- `u = B^T v0`, `v_node = v0 - U i`, `v_port = u - Z i`.
- For active loads A, solve `(Z[A,A] + diag(z[A])) i[A] = u[A]` with zero currents on open ports. Reject singular loaded systems; do not invent a solution. The full loaded-network solution follows by linearity. A second nodal solve with the injection correction `-B i` checks the lift.
- Let `H = (Z + Z^H)/2`. Each resistor e has conductance `g_e>0` and row `D_e = U[a_e,:]-U[b_e,:]`. Exact complex power balance in the suppressed network gives `H = sum_e g_e D_e^H D_e`, a positive semidefinite Gram matrix (the reactive elements contribute no real power). Fixed-node reaction currents perform zero complex power in these excitations. The helper verifies equality, not just a numerical eigenvalue test.
- `P = Re(i^H u) - i^H H i = sum_j Re(v_j conjugate(i_j))`. For independent passive loads all individual real load powers are nonnegative. The diagonal-only prediction drops the off-diagonal transfer terms and is only a counterfactual of separate single-port loading, not a simultaneous solution. If an isolated diagonal problem is singular, its prediction is `null`.

## Bound versus realizable matching

If `H` is positive definite (exact leading principal minors positive), complete the square over all complex port current vectors:

`i* = (1/2) H^-1 u`

`P_max = (1/4) u^H H^-1 u`

`P_max - P(i) = (i-i*)^H H (i-i*) >= 0`.

This is an upper bound even if the maximizing current cannot be supplied by the admitted independent passive loads. Compute `v* = u - Z i*`. For every nonzero `i*_j`, the required impedance is `v*_j / i*_j`; for zero current, use an open load. Only label the bound attained if every required finite load is nonzero and passive, and real at DC. Positive definiteness ensures every such loaded system is nonsingular: its Hermitian part on active ports is positive definite. The constructed load witness realizes exactly `i*`. If a required impedance is negative-real or zero, report the relaxation bound only; do not call the relaxed optimum attainable, or claim a sharp feasible optimum. When H is singular, the helper deliberately gives no positive-definite bound certificate; this is not evidence that physical power is unbounded. Other constrained objectives may require a different optimization problem.

## Worked contrast

With 12 V ideal source, 2 ohms shared series resistance, and 1 ohm private resistance from the shared node to each of two ports, `u=(12,12)`, `Z=[[3,2],[2,3]]`. Two 3-ohm loads give `i=(3/2,3/2)`, `v=(9/2,9/2)` and aggregate power `27/2` W, not the 24 W predicted by adding separately matched one-port powers. With both loads at 5 ohms the attainable maximum is `72/5` W. The power gap for 3 ohms each is `9/10` W. Adding independent injections `(22/5,-33/5)` A at the ports changes `u` to `(12,1)` without changing Z. The relaxed current is `(17/5,-21/10)` A, and the second required load is `-5/21` ohm. It is inadmissible; report the bound, not a passive optimum. The example concerns an ideal network, not a physical source safety claim.

## Executable contract

Run `python -B scripts/multiport.py examples/shared-source.json`. The input is the existing nodal schema **without** `port` or `load`, plus `ports` (1..4 ordered two-node arrays) and `loads` (aligned list of null/open or rational real/complex impedances). Output real/complex values use rational strings and `[real,imag]` pairs, matrices are row-major, `outside_ports` uses zero-based indices. The output contains Z, open/loaded voltages, load currents and powers, full lifted node voltages, exact reciprocal/Gram/lift checks, diagonal-only contrast and the power-bound disposition. The old one-port CLI and schema are unchanged. The tests compare direct physically stamped resistor/RLC loads with the reduced solution and cover singular/resonant, negative impedance, reversed and parallel port cases.
