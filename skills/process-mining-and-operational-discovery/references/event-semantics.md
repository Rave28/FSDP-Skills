# Event semantics and conformance

## Observation contract

Use one row per unique physical/log event, a separate event-object relation (role-qualified), and separate object-object links and time-varying attributes when relevant. Identify activity instances rather than pairing start/end by activity name alone. Preserve event occurrence intervals, logged/recorded times, clock, availability, lifecycle stage and logging completeness. OCEL 2.0 supplies event/object representation, not proof that the timestamps or resource claims are physically accurate.

Case projection onto an object type creates (event ID, object ID) pairs. Count both distinct event IDs and projected rows; multiplicity can be legitimate per-order exposure yet invalid for physical service time. A single batch service lasting two minutes for two orders is two machine-minutes, not four machine-minutes; four order-minutes of exposure may be a legitimate different metric. Multiple qualifiers linking the same event/object pair are not two events. Preserve missing non-selected objects and shared-resource effects.

## Rival reconstruction

Two orders O1/O2 share batch B1 and machine M1. Recorded events: create both at 0, register batch at 4, service start at 10, service end at 12. The OCEL-shaped synthetic record is in `examples/object_projection.json`. Its time field is a recorded timestamp; do not assume that is occurrence time. The log has five unique events and eight order-projected rows, three additional rows. The registration, start and finish are each shared once. Its two-minute service is not two separate operations.

Four candidate mechanisms have the same visible rows. In the first three, true gates (resource, input, procedure) are (10,4,9), (4,10,9), and (10,10,9). The actual start is 10 and finish 12. A fourth has true gates (4,4,4), actual start 4, finish 6, and six minutes of recording lag on both service events. The batch registration time is a fixed earliest floor 4. No one of these latent gate assignments is implied by the log. Independently establishing actual occurrence times excludes the fourth but does not separate the others. In a real process the gate list might itself be incomplete; neither the finite list nor timestamps alone settle that.

## Partial-order practice

Build an occurrence graph using verified prerequisites and lifecycle/resource relationships. Use time intervals to exclude impossible orders, not to claim causal edges. When two events are both timed at the same instant or uncertainties overlap, retain all admissible orders unless other evidence resolves them. A resource-capacity violation is meaningful only for true occupancy intervals and valid shared resource identity. When an event is missing distinguish not executed from not logged, depending on coverage. For model conformance with multiple possible histories, classify universal pass/fail only over a nonempty admitted model set; report mixed alternatives and a distinguishing observation when meaningful.

For actionable conclusions use the compatible actual process, not a written policy assumed to describe execution. A discovered path or directly-follows graph is descriptive; a causal mechanism needs support. An observed sequence may change when the proposed intervention changes queue order. Do not use the clock, record or resource ontology as an implicit causal model.
