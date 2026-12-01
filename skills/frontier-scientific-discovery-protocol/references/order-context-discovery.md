# Matched-order contrast and revealing contexts

## When the operation earns its place

Use when two permitted operations are available but their interaction is hidden by the current observable. Keep the multiset of actions fixed and vary order. If a difference is invisible, search for a *common subsequent context* which converts that latent difference into an observable one. This can reveal a missing coupling, identify a useful experiment, or certify that the offered observation/action interface cannot see the effect. Do not insert a contrast into a sufficient direct proof. These are standard affine and invariant-subspace identities assembled into an optional discovery operation; no global originality or method advantage is asserted.

## Exact model and signed contrast

Let F(x)=Ax+a and G(x)=Bx+b on an n-dimensional real vector space with fixed coordinates. Both orders must be feasible from the same prepared x, under the same parameter values. The order difference is

    d(x) = G(F(x)) - F(G(x))
         = (BA-AB)x + (B-I)a - (A-I)b.

Proof: distribute both compositions and subtract. In the parameterized increment model F_s(x)=x+s(Ax+a), G_t(x)=x+t(Bx+b), the difference is exactly st[(BA-AB)x+Ba-Ab]. This is an identity for these finite affine maps, not a truncation formula for continuous flows. Even commuting linear parts can yield noncommuting affine maps because of the offsets. Equality at one prepared x or one readout does not prove that the maps commute globally.

A common affine suffix H(x)=Mx+h sends an endpoint difference d to Md; its offset cancels. With a fixed scalar readout c (row vector) and the same additive readout offset, a chronological suffix H1,...,Hk has signed contrast c M_k ... M_1 d. The same action law and offset must apply in both histories. Order effects due to changed timing, different resets, state constraints, or readout drift cannot simply be attributed to the commutator. If a separate justification gives a difference-error bound E on the two readings, an observed contrast D certifies nonzero model contrast only if |D|>E. An exact nonzero prediction alone need not be stably distinguishable.

## Finite revealing-context theorem

Suppose every finite word in a fixed finite library of common affine suffixes is admitted in both histories, with fixed linear parts M_i, and the readout row c is fixed. Define row spaces

    U_0 = span{c},
    U_(k+1) = U_k + sum_i U_k M_i.

By induction U_k is the span of c times all products of at most k library matrices. Multiplication on the right corresponds to PREPENDING an operation in chronological execution. If U_(k+1)=U_k, that row space is invariant under right multiplication by every M_i; no later stage grows. For c nonzero the initial dimension is one and the ambient dimension is n. Thus U_(n-1) is stable (possibly earlier). If c=0, every word is blind.

Consequently some common suffix reveals d if and only if d is not annihilated by U_(n-1). If any word reveals it, a word of length at most n-1 reveals it. If all basis rows annihilate d in the stable row space, no word of any length in this library reveals it. This does not exclude a different observation, action, preparation or physical regime.

Constructively, perform breadth-first row generation with exact independence tests. Keep a row only when it increases the span, with its chronological word. At depth k the retained rows of length at most k span U_k: a discarded shorter row is a combination of retained rows of no greater depth, so each of its extensions is in the span of extensions of those rows. The first retained row with nonzero action on d therefore gives a shortest revealing word. If the queue is exhausted, the retained basis spans the invariant row space. The helper `scripts/order_probe.py` implements this rational finite model. It returns a partial basis on success and a full invariant basis on blindness. It never executes an intervention. No combinatorial word search is needed once a spanning basis is available.

## Worked construction: expose a latent order effect without a new sensor

Take x=(u,v,w), F(u,v,w)=(u,v+1,w), G(u,v,w)=(u,v,w+v). The two orders have difference (0,0,1) for every common initial state. The sensor measures u; its immediate contrast is zero. Suppose the allowed common suffixes are

    H(u,v,w)=(u,v+w,w), K(u,v,w)=(u+v,v,w).

Either alone still gives zero readout contrast. H then K maps the difference to (1,1,1), giving contrast 1; K then H maps it to (0,1,1), still blind. The minimum suffix length is two, and n-1=2. This attains the universal length bound in this model. The construction shows why changing the sequence of existing operations can be more useful than adding another sensor. It is not a field instrument or proof that these operations are feasible on any particular apparatus.

A complementary obstruction: with only diagonal suffix matrices and c=(1,0,0), d=(0,0,1) remains invisible under all words. A changed coupling or new observation is necessary to resolve this discrepancy within that interface; additional repetitions do not help.

## Generate a second consequence: choose a preparation instead of a suffix

Write d(x)=Kx+q, with K=BA-AB and q=(B-I)a-(A-I)b. Suppose the admitted common preparation family is exactly x0+V for a linear subspace V. Let U be the stable row space above. All permitted preparation/suffix contrasts vanish if and only if

    r(Kx0+q)=0 and rKv=0 for every r in a basis of U and v in a basis of V.

Necessity: evaluate x0 and x0+v and subtract. Sufficiency: use linearity and the span property. If the condition fails, a basis row and either x0 or x0+v supply an explicit witness; a word for that row is already available. The conclusion requires the offered preparations to be genuinely admissible, including both subsequent action orders and the common suffix. A bounded or state-dependent preparation class needs its own feasible witness. It does not follow that all entries of K or q are identifiable from a single nonzero contrast.

## Reuse and stop boundary

When independent mechanisms suggest the same marginal response, look for a matched-order contrast and an admissible revealing context. When the stable row space is blind, change the observable, preparation or available coupling rather than repeating equivalent experiments; preserve the original no-go. In physics, do not conflate these finite affine maps with Hamiltonian or stochastic evolution without deriving the actual bridge. In real experiments match initial state, calibration, duration and history-dependent constraints; if they cannot be matched, model the resulting nuisance explicitly. In artistic or conceptual work, use the idea as inspiration without importing the theorem's guarantees.

The finite word theorem is proved here. Executable tests verify selected rational instances, an independent bounded word oracle and invariant-span certificates. No physical experiment, independent model comparison, or prior-art novelty review has been performed.
