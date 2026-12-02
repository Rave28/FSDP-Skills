# Joint versus local feasibility — conceptual examples

**Pairwise-but-not-global:** Three distinct exams A, B, C occur at the same mandatory hour, with one exam per room and only rooms R1/R2 available. Every *pair* of exams can be assigned distinct rooms, but all three cannot fit simultaneously. The jointly binding room-capacity condition fails. This conclusion requires the stated same-hour/no-sharing assumptions; adding a third slot changes the problem.

**Matching specialization:** With each task `t` assigned one eligible room in set `N(t)` and one task per room, a bipartite matching covers all tasks iff every task subset `S` has at least `|S|` distinct eligible rooms in `N(S)` (Hall). This characterization does not automatically cover a timetable with sequence dependencies, course duration, teacher availability and dynamic rooms.

**Local repair trap:** Moving one class to a vacant room may conflict with a teacher's simultaneous assignment in another class. Expand the affected-constraint neighborhood and validate the *joint* assignment before calling the repair feasible. A failure to find a greedy repair is not proof none exists.

These are explanatory design cases only; no solver, model-comparison run or school-system modification was performed in Stage J3.
