---
name: feedback-control-synthesis
description: 'Plain language: design a controller that keeps a machine or system stable and on target despite disturbances and actuator limits. Construct realizable feedback controllers, observers, reference tracking and actuator-feasibility certificates when sensing, actuation, unstable modes or disturbance rejection change an engineering result. Use for state-space control design, controllability and observability, pole assignment, output feedback, equilibrium tracking, feedback redesign and certified unsaturated operating envelopes. Distinguish ideal closed-loop stability, observer convergence, disturbance bounds, command limits and actual plant performance. Not routine forward simulation, controller tuning without a plant/target, general robust policy synthesis alone, or physical safety certification.'
---
# Feedback Control Synthesis v1.0.1-local

Construct an actual feedback law, observer, feasible operating envelope or a precise obstruction. Start with the smallest adequate controller, not an automatic sophisticated design.

## Bind the loop before choosing gains

State the plant equations, units, continuous versus discrete time, sample/actuation order, measured outputs, available state, process and measurement disturbances, input and state limits, target reference, initial conditions and model validity regime. For linearization keep the expansion point, valid neighborhood and nonlinear remainder. A mathematical gain does not imply an actuator can realize it. Preserve actual delay, saturation, and unavailable measurements. An ideal state feedback law is not automatically implementable from output measurements.

## Construct the missing feedback mechanism

- For linear state-space design, determine controllability/stabilizability and observability/detectability for the stated actuators/sensors. Full rank suffices for arbitrary pole placement; rank deficiency does not alone rule out stabilization or a target-specific estimator. Exhibit the uncontrollable or unobservable mode when consequential. Choose appropriate poles, damping, bandwidth, robustness and tracking requirements from the actual task, not arbitrary pole speeds.
- For discrete SISO full-rank plants construct Ackermann state feedback and its dual observer; verify the actual closed-loop characteristic polynomial independently. Use the estimator timing `u=u*-K(hat_x-x*)`, `hat_x_next=A hat_x+B u+L(y-C hat_x)` for the supplied helper. Derive the augmented true-state/error transition, including common process noise. Separation of nominal poles is not separation of actuator or transient constraints.
- Solve the reference equilibrium `x*=Ax*+Bu*`, `Cx*=r` before claiming tracking. When a constant unknown disturbance or model mismatch matters, consider an internal-model/integral augmentation and recheck augmented stabilizability, equilibrium and saturation. A reference feedforward command alone does not reject an unknown persistent disturbance.
- For constrained, sampled, delayed, nonlinear or switched feedback, construct the actual admissible state/command trajectories or invariant sets. Use a reachable-envelope or robust policy alternative if linear feedback violates the requirements. Never infer safety from a stable spectrum or treat a failed sufficient bound as an impossibility proof.

## Verify an operating envelope

Use block contraction when a stable matrix has a poor one-step induced norm. For the exact augmented transition `z+=M z+G d`, independent primitive box `|d|<=r_d`, find a block m with `||M^m||inf<1`. Preserve shared disturbance channels in `G` before taking absolute values. Construct a block-boundary invariant box large enough for the initial set and accumulated disturbance. Check the command at every intermediate phase with the actual linear map, and include the equilibrium command. If the resulting bound fits the actuator limit, it justifies an unsaturated trajectory by induction under the declared model; otherwise improve the certificate/controller or retain uncertainty. Check required physical state/output limits separately.

## Executable operation

Read [controller and tube contract](references/control-contract.md). Run `python -B scripts/control.py examples/servo.json` or `examples/tube.json`. The SymPy helper constructs exact real-rational stable poles for discrete SISO plants of 1..4 states, a full-order output observer, optional unique constant-reference equilibrium, and optional all-time disturbance/command bounds for the specified feedback. `examples/saturation-unresolved.json` demonstrates a failed sufficient command bound. Unsupported root and tube fields fail closed; do not silently drop delays, feedthrough, shared disturbance constraints or asymmetric input bounds. Do not claim general optimal controller synthesis, arbitrary robust control, a delay-compensated or saturated controller, or hardware validation from this helper.

Use Dynamical Stability & Reachability for verification of a declared system or switched dynamics, Robust Intervention Designer for nonanticipative policy design across uncertain dynamics or actions, Signal & Inverse Operator Design for reconstruction/filtering, Physical Inverse Design for actuator/sensor architecture, and Model Composition for plant interconnection. Invoke only the distinct needed operation. Return gains or obstruction, model and timing, actual verified properties, remaining constraints and operating regime.
