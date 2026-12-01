# Worked field-admission contrasts

## SFA-01: Exact simulator, non-identifiable field model

Simulation: `y=q`, so target `q` equals `y` exactly.

Field: `y = g*q + b + e` with unknown gain `g`, offset `b`, and error `e`.

Two admissible hypothetical states even with `g=1` and `e=0`:
- state A: `q=1`, `b=0`, observed `y=1`;
- state B: `q=2`, `b=-1`, observed `y=1`.

The same observation supports different targets; one ideal sample does not identify `q` under the stated field nuisance. A calibrated offset or independent measurement might restore identification, but must itself be observed or justified. Verdict: `SIMULATION_ONLY` and `UNIDENTIFIABLE_UNDER_STATED_MODEL` for single-sample recovery, not proof the ideal model is wrong.

## SFA-02: Intermittent network pressure event

Simulation predicts an event label from a single pressure transient. A plausible field rival is that a pump restart or valve action produces similar transient features. Define time-aligned action logs, pressure/flow reference channels, site heterogeneity, sensor clock drift and threshold-dependent false alarms before claiming leak detection or flood warning. A held-out synthetic sequence with the same generator cannot distinguish the rival. This is a **study-design example**, not observed hydraulic evidence or a performance estimate.

## SFA-03: A valid theoretical-only request

The user asks whether the idealized inverse equation has a unique solution, not whether a physical instrument achieves it. Solve the mathematical question directly or use `fsdp-observability-design`; do not insist on field tests to accept a conditional theorem. This is the negative activation control.
