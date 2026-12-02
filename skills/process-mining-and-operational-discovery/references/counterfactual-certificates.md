# Counterfactual bottleneck certificates

## Gate envelope

Assume a nonempty set J of necessary gates can each be advanced by the same feasible amount d>=0; all other gate times, start rule and downstream service are unchanged. S=max_i g_i. Put A=max_{i in J} g_i and M=max_{i not in J} g_i. After the action S'=max(A-d,M). If A>=M, S=A and S-S'=min(d,S-M); if A<M, S=M and gain is zero, also the formula. If all gates advance, gain=d. An invariant release/registration floor belongs among unchanged gates. If selected gate changes differ or a floor is clipped, use actual counterfactual gate values; a floor modeled as unchanged is sufficient when it represents the clipping.

Given an actual start S and only an unchanged envelope M in [mlo,mhi] with mhi<=S, gain lies in [min(d,S-mhi),min(d,S-mlo)]. This is an outer bound unless every envelope value is compatible; no assumption that independent error extrema are jointly attainable. If measured on the same clock as S, a shared additive offset cancels in S-M. With signed readout error bound e_S and e_M, the difference error is at most e_S+e_M; tighter joint bounds may be possible. Unknown unequal offsets or record lags require separate reference. No bound if an unknown gate may have been omitted.

## Fixed-network result

For a nonempty compatible world set W and a finite fixed DAG with source time 0, all nodes anchored, earliest starts and feasible additive edge weights, write T(w)=max_p L_p(w), where p runs over all source-target paths. Let a proposed action decrease each edge e by a nonnegative world-independent d_e not exceeding its weight in any admitted world. It preserves topology, ordering, semantics, and exogenous conditions. Then d_p=sum_{e in p}d_e and T'(w)=max_p(L_p(w)-d_p). Subtract to obtain

    G(w)=T(w)-T'(w)=min_p (T(w)-L_p(w)+d_p).

Finite min and inf commute: inf_w G(w)=min_p (d_p+s_p), where s_p=inf_w(T(w)-L_p(w)) is minimum baseline slack in that path. Thus a uniform gain h>=0 is equivalent to d_p>=max(0,h-s_p) on every path. A path never critical can still impose a positive constraint when its minimum slack is smaller than h. If W is compact and all lengths continuous, minima are attained; otherwise report infima. Different compatible graph structures need separate complete path sets; an action effect varying with w must remain inside the infimum. Additive path reductions must correspond to one feasible shared intervention; do not optimize independently impossible edge reductions.

For affine path weights and a nonempty bounded polytope W, minimize t over w in W with t>=L_q(w)-L_p(w) for every q; this returns s_p. With observed exact completion, compatibility can be a union of polytopes (one active path at each observed max). Keep every feasible branch and take the minimum. Use exact arithmetic or validated bounds for guarantees; a numerical LP result alone needs tolerances/verification. For a finite set, the optional helper returns each min-slack witness and an exact finite-world gain interval.

## Continuous worked example

Three complete path lengths are A=12+x+y, B=12+x-y, C=11.5+x, x,y in [-1,1] (minutes). x is a common additive timing factor, y changes relative branch durations. T=12+x+abs(y). Minimum slacks are 0,0,0.5. The C path is never critical. Cutting A alone by 3 gives gain [0,1.5]. Cutting A and B by 3 gives [0.5,1.5]. Also cutting C by 1.5 gives [2,3]. For a required gain of 2, path requirements are (2,2,1.5); exactly these reductions give gain 2 for every world. No independence assumption about the shared x is made. These are admissible parallel-path mathematical networks, not measured operational durations.

## Failure boundary

Resource order is not necessarily invariant. Under work-conserving nonpreemptive FCFS on one initially free machine, A has release 1 and service 1, B release 2 and service 10. A finishes at 2. Advancing B's release to 0 makes B finish at 10 and A at 11: A is delayed nine minutes. Fixed-order monotonicity is not a property of the changing scheduler. Similarly, omitted gates, discretionary idle time, altered batching, staffing/availability, rework, policy changes, and common demand changes can invalidate fixed replay. Do not bypass actual safeguards or infer action permission from the model.
