# Two-width all-future feasibility: prefix exchange and exact selector

## Contract
Finite independent residual bins with exact nonnegative capacities R_i; two fixed positive widths w and v; indivisible pieces; every piece fits any bin with enough residual capacity; no kerf, shared resources, objective costs, relocation or future observations. For each feasible arrival of either width, choose a bin now that preserves every finite demand multiset jointly feasible with that arrival. The theorem allows positive real widths and capacities with exact floors; the implementation admits only exact rational numbers. It does not certify physical fit, three-width demands, or uncertainty in measured dimensions.

## Pair theorem
Fix arrival type w. For each bin R let n_R=floor(R/w), C_R=floor(R/v), and L_R(k)=C_R-floor((R-kw)/v). For 0<=k<=n_R, L_R(k) belongs to {floor(kw/v),ceil(kw/v)}. The same two choices bound every length-k increment L_R(j+k)-L_R(j). Writing r_R=R-v floor(R/v), L_R(k)=ceil((kw-r_R)/v). A larger remainder has weakly smaller loss at every common prefix length.

For two eligible bins x,y with n_x<=n_y, consider the optimal residual count of v pieces for each total K>=1 w pieces (including the incoming one). If no k in [1,n_x] has L_x(k)<L_y(k), select y. Any optimum that uses y already permits placing the incoming piece there. Otherwise all K w pieces are in x; K<=n_x<=n_y. Moving all K to y has no greater loss, so another optimum uses y. Thus selecting y preserves all future demands.

If some k<=n_x satisfies L_x(k)<L_y(k), select x. The strict inequality implies r_x>r_y, hence L_x(j)<=L_y(j) for every common prefix j. If K<=n_x, any optimum with all K in y can be replaced by all K in x with no greater loss. For K>n_x, an optimum without x is necessarily all K in y, with K<=n_y. Move the first k of those K pieces to x. Since the prefix loss L_x(k) is then floor(kw/v), and the released length-k increment L_y(K)-L_y(K-k) is at least that floor, the new split is no worse. If K>n_y, every feasible split uses x. Thus for every K an optimal split uses x. Counts below the optimal v count can be realized by discarding slots. Putting the arriving w piece in x is therefore feasible whenever the arrival plus the future demand was feasible. A single eligible bin is trivial; no eligible bin means the arrival itself is infeasible.

This argument is symmetric in the width serving as w; it is not restricted to smaller/larger arrivals or to rational ratios. The selector identifies one sufficient choice, not necessarily all preserving choices.

## Lift and induction
Let D(R) be the set of feasible count pairs. Independent bins combine by Minkowski sum. A pairwise winner's successor set contains the pairwise loser's successor set. Adding the same unchanged bins preserves containment. Therefore pair comparisons also certify global successor containment. Among k eligible bins, a sequential tournament retaining each pair winner gives a global successor containing all others in at most k-1 comparisons. The union of these successor sets is exactly the required future set: any packing including the arrival locates it in one eligible bin. Induction proves every arrival sequence with a jointly feasible initial multiset can be placed without relocation. No stochastic assumption or lookahead is used.

## Exact arithmetic and complexity
For rational inputs multiply by the common denominator. With integers and n=n_x, r_x,r_y in [0,v-1], if r_x<=r_y no strict prefix exists. Otherwise count strict prefixes as

    C = sum_{k=1}^n (floor((w*k+v-1-r_y)/v)-floor((w*k+v-1-r_x)/v)).

Every summand is 0 or 1, so C>0 iff the shorter bin passes the strict-prefix test. Use two evaluations of S(n,m,a,b)=sum_{i=0}^{n-1} floor((a*i+b)/m) with m=v,a=w,b=w+v-1-r. Remove quotients of a,b to add a triangular and constant contribution. For reduced 0<=a,b<m, write a*n+b=m*n'+b'. If n'=0 stop. Otherwise count lattice levels j=1..n': the count at level j is floor((a*n+b-m*j)/a), including a possible zero final term. Reindex to obtain S(n',a,m,b'). This is the Euclidean recurrence used in `scripts/two_width.py`; it takes O(log(max(w,v)+1)) integer division/remainder steps per pair after scaling (not a unit-cost bit-complexity or measured runtime claim). The count magnitudes and common denominator affect bit complexity. Very large capacities do not require enumerating their piece counts. Irrational inputs require another exact comparison implementation; do not round and claim the theorem applied to the physical capacities.

## Input/output and examples
`python -B scripts/two_width.py examples/two-width.json` accepts exactly capacities, arrival_width, other_width. Use integer JSON values or rational strings; binary floats, nonpositive widths, negative capacities and unknown fields are rejected. Returns labelled zero-based index or INFEASIBLE_ARRIVAL, scaling factor, comparison witnesses and declared-model status. Witness records give the shorter-bin prefix count, remainders (scaled integer units), strict-prefix count, pair and winner. This is a proof-based selector, not a full packing enumerator.

EX16 counterexample to naive remainder priority: capacities (7,15), widths (3,5), arrival 5. The naive choice 7 loses future (two 3 and two 5 pieces). Prefix selector chooses 15; the required frontier for remaining 5-piece counts is (5,3,2,0). Three widths break the theorem: capacities (3,4), types (2,3,4), arrival 2. Assigning to 3 preserves future 4 but loses future 2+3; assigning to 4 preserves 2+3 but loses 4. Do not extrapolate to 3 widths, correlated fit or nonzero setup/kerf without a newly proved mapping.

Source: ACK EX16 original model and Cycle03 pairwise lift; new general proof and floor-sum selector, ACK Cycle04. Global novelty and causal model benefit are not established.
