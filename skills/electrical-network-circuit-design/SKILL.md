---
name: electrical-network-circuit-design
description: >-
  Construct electrical circuit and network mechanisms when interconnection,
  impedance, source/load interaction, power, frequency or equivalent ports
  changes a result. Use for passive circuit synthesis, exact nodal balances,
  Thevenin/Norton equivalents, DC and sinusoidal RLC analysis, impedance matching,
  electrical power and phase accounting, and measurement-load interactions, including simultaneous coupled port loading
  and joint power attainability.
  Separate circuit-model feasibility, transient behavior, component realizability,
  thermal and safety constraints, and measured electrical performance. Not routine
  arithmetic, generic field inverse design alone, wiring installation, or certification
  of energized hardware.
---
# Electrical Network & Circuit Design v1.1-local

Construct a circuit, port equivalent, load/source design or an obstruction grounded in electrical laws. Use a directly adequate circuit argument before forcing a numerical solve.

## Derive the actual network

Identify topology, directed branch convention, reference, units, controlled and independent sources, port polarity, frequency/time regime, component values and limitations. Use charge/current balance and loop voltage consistency; derive equations from actual connections rather than visual proximity. Distinguish ideal sources, finite source impedance, loading, capacitive initial charge, inductive initial current, steady state and transient response. Do not assume an ideal open circuit is an absent load for all frequencies.

- For linear DC and sinusoidal RLC networks construct nodal admittance and solve KCL with prescribed node potentials/current injections. Check every free-node residual and source current, and power balance with a consistent passive sign convention. For sinusoidal steady state use declared RMS or peak convention throughout. Complex power includes reactive exchange; average dissipated power is its real part. Singular nodes/resonance need a physically justified reference, constraints or dynamic model, not hidden regularization.
- Derive a Thevenin/Norton equivalent at a defined port under the actual linear source model. Open circuit determines the source voltage; suppress independent sources correctly and use a test current or voltage to determine impedance. Retain dependent sources if present in a separate derivation. A single-port equivalent does not preserve internal stresses, multiport behavior, nonlinear limits or all frequency responses.
- Design a desired impedance, transfer response, matching or measurement load from the admitted component class. For a Thevenin impedance with positive real part, conjugate matching maximizes real load power over ideal passive complex loads at one frequency. Construct the realizable series R and required L or C at that frequency. If the objective is voltage transfer, efficiency, noise, bandwidth, thermal margin or safe source loading, solve that objective instead; maximum-power matching is not generally preferred. Verify component voltage/current/power and actual tolerances separately.
- For multiple simultaneously loaded ports, do not sum separately matched one-port powers or drop shared source impedance. Construct the signed port response matrix and solve the joint load equations; certify the full-node lift and dissipative Gram matrix. If the dissipation form is positive definite, complete the square for an aggregate real-power upper bound and test whether its optimizing currents admit actual passive scalar load impedances. Report a relaxation bound separately from an attained optimum; singular forms need a separate argument. Read [coupled loading and power certificate](references/multiport-contract.md) and use `python -B scripts/multiport.py examples/shared-source.json` for the bounded 1..4-port exact operation. Preserve one-port use when it is sufficient.
- For time response, switching, nonlinear devices and distributed networks derive the physical equations and stable operating point before reducing the circuit. Do not infer stability, EMC, transient surge limits or manufacturability from a phasor calculation. Keep energy storage and dissipative loss distinct. Consider loading and calibration when a measuring instrument changes the circuit.

## Executable operation

Read [RLC nodal and one-port contract](references/circuit-contract.md). Run `python -B scripts/circuits.py examples/ac-match.json` or `examples/dc-divider.json` / `examples/current-source.json`. The SymPy helper uses exact rational complex arithmetic for 2..12 nodes, positive ideal RLC branches, prescribed node potentials and independent current injections. It returns KCL/power checks, port open-circuit voltage, impedance, optional specified-load results, and ideal conjugate matching when the real impedance is positive. It does not implement arbitrary MNA/dependent sources, nonlinear electronics, transients, PCB design, high-voltage procedures or safety certification. No physical actions.

Use Continuum Field & Variational Mechanics for distributed fields/waves, Physical Inverse Design for device architecture, Feedback Control Synthesis for feedback laws, Signal & Inverse Operator Design for signal-processing objectives, and Metrology for actual measurements and uncertainties. Keep the circuit-level constructive result and its limitations explicit.
