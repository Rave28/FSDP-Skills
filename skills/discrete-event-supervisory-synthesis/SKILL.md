---
name: discrete-event-supervisory-synthesis
description: Construct supervisory policies for finite discrete-event plants when
  uncontrollable events, illegal states, blocking, completion, partial state observation,
  or coordinated machine/workflow behavior changes admissible execution. Use for maximally
  permissive nonblocking supervision under full observation, adversarial termination
  ranks, event-disabling certificates, elimination witnesses, and observation collisions
  that prevent a proposed state-feedback supervisor from being implemented. Distinguish
  possible continuation, universal eventual completion, actual timing/fairness, model
  completeness, and deployed enforcement. Not routine workflow diagrams, ordinary
  gain control, passive automata learning, generic software testing, or safety certification
  of a real plant. Also use for sampled scalar hybrid flows/jumps with guard-aware
  interval abstraction and sound finite-horizon reach-avoid control. Also use for
  finite one-shot partial-order trace checks and minimum offered precedence repairs.
---

# Discrete-Event Supervisory Synthesis v1.2

Construct a controller that retains useful work while preventing inadmissible event paths. Specify the actual plant state, transition event semantics and timing, uncontrollable events, controllable choices, admissible/forbidden states, marked completion states, observation and effect of stopping. State whether the goal is safety, nonblocking, sure completion, a deadline or a richer language specification. A supervisor cannot disable an uncontrollable physical event. Do not conflate authorization with technical possibility.

## Construct maximal legal behavior

- Under full current state observation, deterministic finite event transitions and state-defined legality/marking, start with all nonforbidden states. Remove states with an uncontrollable transition out of the candidate set, then those with no path to a marked state within it; repeat to a fixed point. Retain every transition whose target remains viable, including all uncontrollable transitions. Restrict to reachable states from the actual initial state. Give the elimination sequence, enabled events and concrete completion paths. The greatest viable set yields the maximally permissive safe nonblocking behavior in this model; if the initial state disappears, do not claim a feasible supervisor.
- Nonblocking means every reachable prefix has some finite completion extension, not that every actual run finishes. A retry self-loop can retain completion reachability but defeat sure progress. To guarantee finite event-count completion against adversarial event selection, use a separate attractor with marked states terminal under an explicit valid stop assumption. Starting at marked allowed states of rank zero, admit a state at the next rank only if all its uncontrollable successors are already admitted, and at least one enabled event (uncontrollable or controllable) can occur. Permit only decreasing-rank controllable transitions. A strictly decreasing rank is a worst-event-count bound, not a wall-clock guarantee. If marked states cannot actually stop, do not use that terminal model silently.
- Check that the synthesized policy can be implemented with available information. For a declared memoryless observation projection, each event physically available at multiple reachable indistinguishable states must have the same required enable/disable decision for the exact proposed policy. Return the conflicting states and event when this fails. An event absent from a state's plant menu imposes no enable constraint there. This audit is not general partially observed supervisory synthesis; histories, diagnosability, belief state and stronger progress requirements may need a different policy.
- When multiple machines interact, construct the actual synchronous/asynchronous product with shared-event ownership, timing, resources and marked meaning before applying a finite solver. Keep an admissible task that may be interrupted distinct from an already completed task, and model legitimate recovery. Unmodeled event races, external service effects, fairness and implementation atomicity remain open.

## Optional exact finite helper

Read [supervisory contract](references/supervisory-contract.md). Run `python -B scripts/supervisor.py examples/nonblocking.json` or `examples/termination.json`. Modes `nonblocking` and `termination` handle a supplied deterministic finite plant with up to 100 states and 64 event names. Optional observation audit for the first mode; use `examples/observation-collision.json`. Standard-library Python. No automatic plant discovery, timed/hybrid continuous dynamics, general language automaton construction, partial-observation synthesis, or deployment. Run `python -B -m unittest discover -s tests -v`.

Use Active Behavior Model Learning for model discovery from traces, Feedback Control Synthesis for continuous or sampled numerical controls, Dynamical Stability for state dynamics, Robust Intervention Designer for different uncertain policies, Human Factors for operator interaction and normative/institutional reasoning for permission semantics. Return the constructed policy or obstruction, formal guarantee and its actual execution assumptions, a witness or counterexample, and any decisive missing observation. No claim of real-system safety from this finite model.

## Hybrid flow/jump supervision (v1.1)

When the plant includes a continuous quantity and mode-dependent guards, construct a sound abstraction rather than treating each continuous state as a discrete label with arbitrary transitions. For each closed interval cell, require the entire cell to satisfy the source safe set and action guard. Compute a complete image for every listed uncontrollable outcome. Unit-duration constant-rate flows in a convex scalar safe interval are safe between samples if both endpoints are safe; affine jumps require the destination to be safe at the decision epoch. Include every destination cell that intersects an image. Do not invent a continuous-time proof for arbitrary sampled affine maps, unmodeled autonomous events, state-dependent guard changes or nonconvex safe regions.

Construct a finite-horizon reach-avoid attractor: full goal cells have rank zero under an explicit stop law; a safe cell has rank k+1 when one selectable action has all possible successor cells of rank at most k. Return the cell observation policy and image witnesses with strictly decreasing ranks. A failed conservative partition certificate is not a proof that the concrete continuous problem is infeasible; refine boundary cells or improve information when warranted.

Read [hybrid interval contract](references/hybrid-interval-contract.md). Run `python -B scripts/hybrid_supervisor.py examples/hybrid-flow-jump.json` or `examples/hybrid-adversary.json`. Preserve the earlier `supervisor.py` full-observation nonblocking and event-count operations. Use Dynamical Stability & Reachability for general flows/reachability, Feedback Control Synthesis for gains and observers, Robust Intervention Designer for other uncertainty policies. No real plant actuation or safety certification.

## Partial-order concurrency and selective ordering repair (v1.2)

When a finite protocol requires each declared atomic event exactly once but does not fix their full order, verify every linearization of the actual precedence relation against prefix legality and terminal obligations. Keep shared state and the set of already completed events together. Merging histories is valid only when future eligibility and state updates agree on this joint pair. A single valid schedule cannot prove all schedules are valid. Construct a violating prefix/complete trace, then search the offered additional precedence edges in increasing cardinality; reject cycles and any transitive ordering of a protected incomparable event pair. Preserve permitted concurrency rather than serialize everything. Verify the same requirements across all schedules of the repaired order. Read [partial-order contract](references/partial-order-contract.md); run `python -B scripts/partial_order.py examples/ordering-repair.json`, `examples/ordering-impossible.json`, or `examples/ordering-protected.json`. This is a finite atomic one-shot model, not a general concurrent-language verifier, liveness/fairness proof or real transaction-system certification. Preserve the inherited finite plant and hybrid supervisor operations. Use Formal Program Transformation for pure-expression semantic changes, Process Mining for actual event evidence, and Human Factors for operator-facing recovery when distinct.
