# Joint circulation and minimum synchronized makespan

## Declared model

Input `size:[W,H]` with integer dimensions 1..12; `obstacles` distinct occupied grid cells; `actors` exactly two objects `{id,size,start,goal}`, with distinct nonempty identifiers, integer side length `size` and integer lower-left anchors. Squares have axis-aligned fixed orientation. Each actor chooses a wait or an axis-aligned translation of one cell in a common unit time. Boundary contact with walls, obstacles and other squares is permitted; positive-area overlap is forbidden. Start and goal placements must be individually valid and pairwise interior-disjoint. Both actors are simultaneously present throughout; they may leave their goal before final joint arrival. Optional `horizon` is 0..1000 and `state_limit` is 1..50000 (default 50000). This is a finite declared movement model, not a walking, robot control, accessibility or evacuation safety standard.

## Exact lift and minimality

For each actor construct the free anchor set by complete cell coverage. For an aligned unit translation, the swept union is exactly the union of its two endpoint square footprints; hence both endpoints valid implies continuous static clearance in this cell model. For the two moving squares, let r_j(t)=a_j(t)-b_j(t), j=x,y. Their interiors overlap precisely when both strict inequalities

    -size_a < r_x(t) < size_b,  -size_a < r_y(t) < size_b

hold at a common t in [0,1]. Each relative coordinate is affine. Intersect the two open time bands with [0,1]; constant coordinates either impose no restriction or exclude overlap. A nonempty strict-band intersection exists exactly when its lower endpoint is smaller than its upper endpoint; equality of two strict band bounds cannot create an isolated positive-area overlap. This avoids both false acceptance of endpoint-only swaps and false rejection of synchronous following just because the individual swept envelopes intersect. It does not certify clearance if touching is forbidden or timing is uncertain.

A joint state is the ordered pair of anchors. Its edges are exactly all combinations of allowed unit moves/waits satisfying that continuous test. Breadth-first search of this finite graph gives minimum joint makespan in integer ticks. It records newly visited layer sizes and reconstructs a complete path. Exhaustion of the reachable component certifies no joint path; a missing individual route is an earlier obstruction. `HORIZON_EXHAUSTED` and `SEARCH_LIMIT` are deliberately not infeasibility claims. The witness is for both final anchors at the same time, not just separate goal visits. The larger of the two individual distances is a lower bound but need not be attainable. For fixed placements this operation complements (does not replace) the original offered-layout solver and declared-observation wayfinding solver. To compare offered layouts, run the joint test on each admitted finite placement, rather than infer simultaneous feasibility from independent shortest paths.

## Discriminating example

`python -B scripts/joint_circulation.py examples/passing-bay.json` gives makespan 4 for two unit squares exchanging opposite ends of a 3x2 free grid, whereas removing the upper row leaves a 3x1 corridor with individual distances 2 and no joint path. A synchronized following move is valid despite intersecting swept envelopes. The tests independently partition each time step at every relative boundary event and check intervening points; generated tiny layout instances use complete product-layer closure to check the shortest makespan or exhaustion. All other original placement and wayfinding contracts remain unchanged.
