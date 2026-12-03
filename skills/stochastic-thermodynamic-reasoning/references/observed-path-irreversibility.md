# Observed-path irreversibility without a coarse Markov assumption

Use when instantaneous/edge fluxes or endpoints lose information about time direction in observed sequences. Keep the earlier stationary current, cycle and protocol operations. A sequence law can be asymmetric even when its observed adjacent pair is reversible. A positive path KL is a declared law comparison, not heat, work, dissipation or evidence of a specific physical mechanism.

## Exact declared experiment

`observed_path.py` accepts `initial`, `forward_stages`, `reverse_kernels_by_forward_stage` (same finite row-stochastic kernel shapes as the protocol helper; 1..12 states, 1..8 stages), `groups` (one nonempty observation label per state), optional `path_limit` (1..300000 generated positive prefixes across the two laws, default 100000). The map is deterministic, time-even and used identically on both aligned paths. Reverse starts with the actual forward final distribution and executes supplied reverse kernels in reverse time order. Pull it back by reversing the sequence of states. This contract assumes identity state involution; odd variables or different observation mechanisms require a separately justified comparison. Prefixes below are projections of the same full pulled-back law, not separate reverse experiments initialized at intermediate times.

For fine path x=(i_0,...,i_H), let F(x)=p_0(i_0) product_t P_t(i_t,i_(t+1)) and R(x)=p_H(i_H) product_t Q_t(i_(t+1),i_t). Enumerate their positive paths with a hard budget. Let y=g(x) and F_y=sum_{x:g(x)=y}F(x), R_y likewise. Evaluate KL with exact rational coefficients and ratios, exact status ZERO / POSITIVE_FINITE / INFINITE, and an ordinary floating approximation only if meaningful. If F_y>0 and R_y=0, supply the actual word as a support witness. Prefix length k marginals use y[:k]; find the first length with nonzero status. By data processing, zero at k does not imply zero at k+1. `SEARCH_LIMIT` is unresolved, not a claim that the laws coincide.

For finite fine KL, the chain rule gives

    D(F||R) = D(F_y||R_y) + sum_x F(x) log((F(x)/F_y)/(R(x)/R_y)).

This last term is the expected conditional hidden path divergence. Its zero/positive status is exact: equality holds iff the fine likelihood ratio equals the observed fiber likelihood ratio for every positive F path. Otherwise provide a fine path and conditional likelihood ratio witness. The positive path conditions also account for reverse-only paths within a positive fiber through normalization. If fine KL is infinite and observed KL finite, the hidden term is infinite; if both are infinite, do not subtract infinities, and return `NOT_RESOLVED_BOTH_INFINITE` for the hidden difference. No coarse Markov model is fitted or assumed.

## Discriminator

`examples/hidden-cycle-word.json`: six states on a stationary cycle, clockwise transition probability 3/4 and counterclockwise 1/4, uniform initial law, same declared reverse protocol under identity reversal, observed binary labels 001011 around the cycle. The adjacent binary pair is reversible, yet longer words distinguish the declared forward and reverse laws. The exact output locates the first such prefix. The identity partition retains full path divergence; the constant partition hides all of it. These are conditional finite-model witnesses, not a general statement about measured binary signals.

Run `python -B scripts/observed_path.py examples/hidden-cycle-word.json`. The tests compare exact support/equality cases, partitions, nonstationary reversal, invalid and limit cases, and 40 independent finite reference calculations with direct fine and observed path sums. Separate mathematical irreversibility from physical thermodynamic interpretation; a real physical claim requires the independently admitted reverse, state semantics, energy balance, reservoir and measurement evidence.
