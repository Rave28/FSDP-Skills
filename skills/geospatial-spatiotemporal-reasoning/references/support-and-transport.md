# Spatial supports and transport certificates

## Geometry-to-inference bridge

On a common valid coordinate system, atomize overlapping regions into disjoint memberships. For nonnegative extensive totals x, observations are M x = y (or bounded intervals). With an admitted fractional coverage model, M may contain known weights rather than binary membership. Preserve masks and unobserved regions; exact intersection area is not exact allocation of nonuniform intensity. Example: two 2 km2 rectangular regions overlap over 1 km2. Their exclusive and common atoms each have 1 km2. Totals 12 and 10 (thousand m3) imply x1+x2=12, x2+x3=10, x>=0. The union is 22-x2 in [12,22]. Both (12,0,10) and (2,10,0) satisfy the data. Area-proportional allocation is an additional assumption, not evidence.

## Transport windows

For finite time slots H of equal positive duration dt and a nonnegative delivered volume v_i, let W_i be its nonempty possible arrival slots. Define x_it>=0 with x_it=0 outside W_i and sum_t x_it=v_i. Peak over H is max_t sum_i x_it/dt. A parcel with any support outside H may be assigned entirely there in the relaxation. For every nonempty subset S of H, packets with W_i subset S must deliver their total within S. The lower bound is

    max_S sum_{i: W_i subset S} v_i / (|S| dt).

It is attained in this independent, divisible model. Proof: source -> packet edges have capacity v_i; packet -> permitted slot edges have capacity total volume; slot -> sink edges have capacity p*dt in H and total volume outside H. By max-flow/min-cut, a full allocation exists iff every constrained subset of slots can accommodate all packets confined to it. Equivalently, Hall's capacity inequalities hold: any packet subset has enough total capacity in its union of allowed slots. For interval W_i and contiguous H, every subset S decomposes into disjoint consecutive runs. Each W_i contained in S is contained in exactly one run. Its density is bounded by the maximum run density, so consecutive intervals suffice. Noncontiguous H or supports require the subset version or a general flow method. For zero total volume the zero witness suffices. The upper peak is max_{t in H} sum_{i:t in W_i} v_i/dt; attain it by directing every contributing packet to that slot, with arbitrary other allocations.

For 15-minute slots, 9000,8000,7000,8000 m3 and arrival supports 2..4,3..4,3..5,7..8, 24000 m3 is forced within slots 2..5. Peak >= 6.666... m3/s, sharp by the flow witness. Whole-horizon mean 4.444... is weaker. Exact bin or flood stage is NOT identified. This is a transport adaptation of a known maximum-density scheduling result (Yao, Demers, Shenker, 1995).

Shared parameter counterexample: two indivisible-in-time rigid packets of volume 6 released at times 0 and 1 share one delay d in {1,2}. Supports [1,2] and [2,3]. In the divisible independent relaxation the minimum and maximum peak per unit slot are 4 and 12. In the rigid shared-delay model each peak is exactly 6. The relaxed interval is sound but not sharp for that physical class. Gapped W={1,3}, v=6: true min 3 over three bins, while consecutive-window-only scan gives 2. Never fill a gap without labeling relaxation.

## Joint spatial and temporal constraints

If atom totals are unknown, do not minimize each atom separately. Introduce x_it and substitute sum_t x_it for x_i in every observation constraint. Minimize p with sum_i x_it <= p*dt for t in H and the same support constraints. A linear program yields a numerical candidate; supply an exact witness and a lower certificate or justified solver error for a hard guarantee. If interval volumes are known only by valid lower bounds, dropping extra nonnegative contributions and allowing independent arrivals gives a conservative lower bound, not a tight upper bound. For actual rivers, routing, backwater, attenuation/storage, local rainfall, losses, capacities and rating curves must be separately justified; the helper certifies no real flood alarm.

Example of the two overlapping regions above: W1=2..4, W2=3..4, W3=3..5. All R1 volume 12 must arrive in 2..4, so the minimum peak is at least 4 volume units/slot. With x=(6,6,4), allocate x1=(4,2,0) at 2,3,4, x2=(2,4) at 3,4, x3=(0,0,4) at 3,4,5. Four units/slot is attained. Independently minimizing x1,x2,x3 gives only (2,0,0), an unnecessarily weak nonjoint bound. Never claim that overlap geometry established uniformity.

## Transfer boundary

The same model applies to conservative parcel or passenger arrivals over a road network, or load arriving through a latency-bounded service network, if parcels, destinations, independent supports and units are justified. It does not directly model reactive pollutants, nonlinear queues, event synchronization, or pressure-wave propagation without a correct conservation/support bridge. For nonconservative transport use delivered mass bounds and a proven path/state model.

Sources: Goodchild, Anselin & Deichmann (1993), DOI 10.1068/a250383; change of support, DOI 10.1093/biostatistics/2.1.31; OGC CRS WKT, https://docs.ogc.org/is/18-010r7/18-010r7.html; Yao, Demers & Shenker (1995), DOI 10.1109/SFCS.1995.492493. These are background mechanisms, not claims of worldwide originality or field performance.
