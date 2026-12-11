# Exact future preservation for divisible-width chains

## Model and theorem

Finite independent residual bins R_i >= 0; fully compatible indivisible widths
0 < w_1 < ... < w_k, where each w_(j+1)/w_j is an integer. No kerf, no
coupling, no reallocation. All finite future demand counts are nonnegative
integers. The arbitrary-two-width theorem remains applicable when there are
only two widths, even without the divisibility condition.

Define C_j(R)=sum_i floor(R_i/w_j). A demand vector c is feasible iff

    sum_{l>=j} c_l * (w_l/w_j) <= C_j(R), for every j.

Necessity: assigned pieces of widths at least w_j consume exact integer
w_j-slots; smaller pieces can be ignored for this inequality. Sufficiency:
assign the widths in descending order. Placement of any larger piece removes
exactly w_l/w_j of the remaining w_j-slots, regardless of the selected bin.
Thus at level j the aggregate residual slots suffice by the displayed
inequality. Greedily distribute that level among bins with residual slots.
This supplies a simultaneous original packing, not separate per-level witnesses.

For an arriving w_j, let loss_l(r)=floor(r/w_l)-floor((r-w_j)/w_l)
for an eligible bin r>=w_j. For l<=j, all bins lose exactly w_j/w_l.
For l>j, loss_l belongs to {0,1}; a loss of 1 occurs iff r mod w_l < w_j.
Because the moduli form a divisibility chain, if a larger modulus has loss 1,
then every smaller modulus above w_j also has loss 1. Higher-level losses
are therefore an initial block of ones followed by zeros. All candidate
vectors are totally ordered componentwise. Choose a bin minimizing the
number of higher-level lost slots (ties arbitrary).

Its successor slot vector dominates every other eligible successor. By the
exact simultaneous-feasibility characterization it can realize every demand
that any alternative successor can realize. Every originally feasible full
multiset including the arrival has some first-bin realization, so this choice
preserves exactly all possible future demands. Induction gives success for
every order of an originally feasible multiset. O(n*k) floor/comparison
operations with explicit candidate-loss output; bit lengths and actual
output-size costs are separate. The proof applies to exact real capacities
and widths satisfying the integer-ratio condition; the helper accepts
rational inputs and returns exact Fraction strings. For JSON use integer
or rational/decimal string inputs (avoid binary floats if decimal intent
matters). Empty eligible menus return NO_FEASIBLE_PLACEMENT. The count
checker `feasible` requires the complete declared demand vector.

## Adverse and operational boundaries

Chain condition is sufficient, not necessary: the preserved two-width
algorithm handles arbitrary ratios. No universal claim for three arbitrary
widths. For capacities (3,4), widths (2,3,4), first arrival 2, future {4}
and future {2,3} require opposite first placements. With kerf, incompatible
materials, defect zones, different usable lengths or shared machinery,
rederive the feasibility characterization; a coordinatewise slot bound
alone may not produce a jointly feasible packing. No manufacturing action,
physical fit guarantee, field observation or model-performance benefit.

## Use

    python -B scripts/divisible_widths.py examples/divisible-widths.json
    python -B -m unittest discover -s tests -v

This optional operation was developed as a separate conditional theorem in
ACK Cycle05 LDR-06B from the EX16 three-width obstruction. It does not replace
the earlier two-width exchange, frontier, witness or reduction operations.
