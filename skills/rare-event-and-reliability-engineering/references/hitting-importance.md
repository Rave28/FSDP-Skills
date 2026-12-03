# Exact deadline hitting event and importance-sampling support

Use the finite hitting transform when the target is a first hit of a declared state set by a finite deadline and a proposal law may bias or amplify a rare-event estimator. The finite Markov-additive eigenpair transform remains a separate operation; do not reuse its asymptotic or terminal factor assumptions blindly.

## Contract

`hitting_importance.py` accepts `P` (1..12 state row-stochastic matrix), `initial_state` (zero-based integer), `target` (nonempty unique state IDs), `horizon` (0..24), and optionally `proposal` (one stochastic matrix for each transition time). Input probabilities are bounded exact integers or rational strings. Stop on the first hit, including an initial target, or at the deadline; rows after stopping are irrelevant. A target need not be absorbing in P. The process law and fixed initial state are premises, not inferred from observed failures. Proposal paths outside P support are allowed and contribute zero to the event estimator.

For t=H define h_H(i)=1 on the target, zero otherwise. For earlier t set h_t(i)=1 on the target and sum_j P_ij h_(t+1)(j) outside. The target probability is p=h_0(i0). For p>0, outside the target where h_t(i)>0, choose

    Q*_t(i,j)=P_ij h_(t+1)(j)/h_t(i).

Use arbitrary stochastic rows (here P) at irrelevant zero-committor or stopped states. Along any stopped event path in the positive original support, the likelihood P(path)/Q*(path) telescopes to p, because the final h is one. The proposal reaches the event by the deadline almost surely and the estimator has variance zero. This is an exact conditional-law benchmark, not a practical variance reduction promise: computing h exactly already solves the probability problem. For p=0, report no conditional law; the event indicator has zero mean/variance.

## Arbitrary supplied proposals

Only event support is needed for the stopped estimator Z=1_event P(path)/Q(path), not support of all original non-event paths. Check every P-reachable positive event prefix outside the target and every edge with P_ij h_(t+1)(j)>0. A zero Q on such an edge yields an actual original positive event path by concatenating a reachable prefix, this edge and a positive committor suffix. Return `EVENT_SUPPORT_MISSING`, with the path and zero edge; do not report an unbiased estimator's variance for that proposal.

If support is complete, the exact first moment is p. The second moment is the sum over stopped event paths of P(path)^2/Q(path). Compute backward with u_H=1_target, u_t=1_target on stopped states and otherwise

    u_t(i)=sum_{j: P_ij h_(t+1)(j)>0, Q_t(i,j)>0} P_ij^2 u_(t+1)(j)/Q_t(i,j).

Only relevant reachable event prefixes must satisfy support; terms omitted at unreachable states cannot alter the initial sum. The variance is u_0(i0)-p^2; nominal sampling has second moment p and variance p(1-p). This proves exact model moments for independent proposal paths, not empirical confidence or real equipment reliability.

## Example and checks

For two states, P_00=3/4, P_01=1/4, start 0, hit 1 within two steps: p=7/16. Conditional proposal at the initial row has probabilities (3/7,4/7), then a remaining one-step non-hit state must enter the target. Second moment 49/256, variance 0, nominal variance 63/256. If a proposal suppresses the first-step hit it excludes an event path even though later hitting is still possible. The supplied-support checker returns that witness, not an optimistic variance. Tests include 50 fixed-seed independent enumerations of stopped paths and zero/certain events, nonabsorbing target, proposal-only edges, invalid data, and complete support with omitted non-event paths.

Run `python -B scripts/hitting_importance.py examples/hitting-deadline.json` and the owner's test suite. Do not use for unauthorized real failures, unsafe testing, or hardware certification.
