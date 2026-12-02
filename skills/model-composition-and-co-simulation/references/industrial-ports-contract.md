# Shared-port industrial composition

This operation owns the **coupling** between upstream conversion, intermediate storage, downstream conversion, customer backlog and common resource capacities. Use Inventory & Production System Design for stand-alone stochastic replenishment policies, Queueing & Service System Design for stochastic waiting, Collective Constraint Feasibility for arbitrary schedules/assignments, and Reliability for inspection/repair decisions. Do not claim a stationary waiting distribution from this deterministic finite model.

## State, clocks and resources

One period has opening state (raw R, intermediate I, finished F, backlog B). An exogenous raw arrival a must fit raw storage at arrival, before production. Upstream quantity u uses at most R+a; downstream quantity v uses at most **opening** I. Each is a nonnegative integer limited by its stage capacity. Intermediate units produced in the period become available only next period. Both stages consume declared resource vectors g_u*u+g_v*v against the same period capacity C (e.g. crew-hours, energy units, machine slots); no individual optimum can spend the shared budget twice. Each conversion is one input unit to one output unit. Downstream finished units can serve current or prior demand in the same period. Set served s=min(B+d,F+v). Update

    R'=R+a-u
    I'=I+u-v
    F'=F+v-s
    B'=B+d-s

Stock and backlog caps apply at close; raw cap also applies just after arrival. No instantaneous transfer from upstream to downstream, no unmodeled clipping, no lost sales, no negative stock or disposal. Finished goods may use transient staging before service (cap is after service); if that is impossible in a real system add explicit staging bounds. The stock and backlog identities sum(R',I',F')+s=sum(R,I,F)+a and B'+s=B+d are exact. Model resources as jointly consumed per period, not a detailed within-period shift schedule. A physical realization needs compatible concurrency, calendars and conversion yields.

Minimize total resource use cost, closing stock holding cost and closing backlog penalty with explicit minimum terminal stocks and maximum terminal backlog. Known deterministic period data are available before planning. The finite Markov state is sufficient under these assumptions. Enumerate all feasible integer (u,v), use Bellman recursion from terminal constraints, and replay the attaining trajectory. Exhaustion yields a scoped infeasibility result. A search limit is unresolved, not infeasibility. If disturbances or future observations are unknown, replace this deterministic plan by a nonanticipative policy; do not solve a separate clairvoyant schedule for each unobserved future.

## CLI contract

`python -B scripts/industrial_ports.py examples/coupled-production.json`

Required: `mode` (`plan` or `replay`), `initial` four integers, `stock_caps` three integers (<=12), `backlog_cap` <=24, `stage_resources` two vectors of 1..5 integer coefficients (<=12), `periods` 1..8 rows `{arrival,demand,capacity,stage_max}` (arrivals/demands/stage maxima <=12, capacity components <=96), `resource_costs` matching resource vector, `holding_costs` three entries, `backlog_cost`, `terminal_min` three stock minima, `terminal_backlog_max` <=backlog cap. `actions` allowed only in `replay`, one pair per period. Costs nonnegative exact rational strings/integers, numerator <=10^12 denominator <=10^9. Reject bool, float, duplicate keys, malformed/unknown fields. Input <=256 KiB. Plan expansion limit 1,000,000 candidate actions. Statuses: EXACT_FINITE_OPTIMUM, INFEASIBLE_IN_DECLARED_MODEL, SEARCH_LIMIT, EXACT_FEASIBLE_REPLAY, INFEASIBLE_REPLAY, TERMINAL_CONSTRAINT_FAILED. Exact residuals, objective and resource ledger. No device or production control, operational guarantees, stochastic optimization or real data access.

## Worked case and cross-domain certificate

The three-period example starts with 3 raw and 1 intermediate. Demands (1,1,2), labor caps (3,2,2), energy caps (4,3,4); upstream uses (1,1) per unit and downstream (1,2). Upstream-first greedily uses three units at t=0, then can produce at most one final at t=1 and two at t=2, leaving backlog one. Independently chosen local stage actions can also violate shared capacity. Joint plan (u,v)=(2,1),(1,1),(0,2) has no backlog, all 4 served, energy 11. Any plan meeting terminal service needs cumulative v>=4 and u>=v-1, hence u+2v>=11; the witness attains the bound. Nonnegative backlog penalties cannot improve on 11. This independent cumulative certificate is stronger than just a solver status. For a more complex bound, use Optimization & Duality Certificates on a justified relaxation and return the feasible original trajectory.

For maintenance consequences, after maintenance has been chosen and the remaining outage set is actually known before scheduling, compute a separate deterministic production value for each remaining outage set. Use incremental loss relative to the nominal schedule under matched resources/constraints. Retain the full joint loss table if multiple outages share bottlenecks. If conditions are not yet observable, a separate optimal schedule per world is only a perfect-information bound. Recheck timing and feasibility before using the table in a maintenance policy.
