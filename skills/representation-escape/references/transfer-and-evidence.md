# Operation passport, evidence and non-transfer

## Minimal operation passport

- **Trigger:** a specific property needed for the goal is not expressible in the current representation, or there is a grounded reason to suspect an expressivity ceiling
- **Changed operation:** seek a preserved invariant; introduce one admissible primitive or a demonstrably different encoding
- **Potential consequence:** a witness for a previously inaccessible target; a new discriminating question; a sharper impossibility boundary
- **Check:** exact proof, finite closure, constructive witness, or explicit hypothesis with failure case, as appropriate
- **Failure:** the target was already expressible, an added primitive is infeasible, a different target was silently substituted, or candidate yields no new consequence
- **Evidence class:** local check, earlier source report, speculative mechanism, or real observed model behavior must remain distinct

## Distinguish three inventions

1. *New notation for old operation* — not an expressive advance.
2. *New operation but old expressivity* — may improve usability, not reachability.
3. *New admissible operation that increases expressivity* — meaningful representation escape, subject to validity of the grammar and consequences.

A fourth possibility is a **new target** that is worth pursuing even when the original goal remains impossible; mark the reformulation explicitly.

## Cross-domain adaptation

Transfer the relation *invariant → obstruction → lawful new primitive → consequential witness*, not merely the old example. In a new domain state what plays the role of the invariant, which primitives are actually feasible, and what would count as a new distinct capability. If those correspondences are not justified, retain as an analogy/hypothesis only.

## Prior project context and boundaries

This candidate is informed by the FSDP CF-OP01 / Micro-A representation-escape proposals and previous exact finite checks. Those prior reports propose a user-controllable creative strategy, not a confirmed GPT-6 creativity uplift. Historic direct-first runs also reached correct solutions without the intervention (`DIRECT_NONTRIGGER`). The new Skill is a bounded specialization of existing `fsdp-creativity-first`, not an authority to stack both automatically or change frozen trials.

Use this candidate locally as a separate optional artifact. Preserve 00–04, M1/FSDP-META-001, v8 and protected answers unchanged. RaSeen/REFLEX specialist restrictions remain authoritative when relevant. No external testing, model provider calls, publication or global Skill installation is implied by creating this package.

## Generate the feasible family instead of shrinking independent controls

**Trigger:** the requested deliverable is a *family* of constructions, but a coordinate-separable grammar (such as independently bounded design dimensions) cannot be both sound and covering. This is a representational obstruction relative to that interface, not proof that a single design is impossible.

**Operation:** identify the original feasible set F, the actual input grammar G, and its decoder D. Require D(G) subset F (soundness), and F subset D(G) if full coverage is a stated objective. Show the old obstruction: independently chosen coordinates, decoded separately, have a Cartesian-product image. A nonempty non-product F cannot be represented exactly in that class. Change the receiving grammar to conditioned choices or free latent coordinates with a coupled decoder. Do not weaken the hard requirements merely to preserve independence of controls. If the user requires independent physical controls, this change is a different interface; respect that requirement.

**Construction:** for a fixed total B and real bounds l_i <= x_i <= u_i, require sum(l_i) <= B <= sum(u_i). Given a chosen prefix and remaining total R, choose x_i in

    L_i = max(l_i, R - sum_{j>i} u_j)
    U_i = min(u_i, R - sum_{j>i} l_j).

Then subtract x_i from R. The final coordinate is the remaining total. For continuous controls, use x_i=L_i+q_i*(U_i-L_i) with q_i in [0,1]. For integer bounds and integer total, choose an integer in the actual conditioned interval; do not assume rounding continuous coordinates preserves the other constraints. An inequality total can be encoded by a nonnegative bounded slack coordinate when equivalent.

Proof: a prefix is extendible iff the remaining total lies between the sums of the remaining lower and upper bounds. The conditioned interval is exactly the set of next values retaining that property. Inductively every generated prefix has a completion and the last value obeys its bounds. Conversely any feasible vector has each coordinate in its conditioned interval, and each such value is attained by a control choice (for a singleton interval, any q_i suffices). Thus the grammar generates exactly F under these assumptions. For an integer interval, all intermediate integer totals between the sums are attainable by distributing the residual among integer capacities. This supplies an explicit decoder and coverage argument, not just a proposed feasibility test.

**Worked obstruction and escape:** in a simplified circular design, let a hole radius and reserved wall thickness have fixed minima, with additional margins x,y >= 0 and total available margin x+y <= B, B>0. The complete feasible triangle includes (B,0) and (0,B) but not (B,B). A safe axis-aligned independent rectangle can cover at most B^2/4 area, versus B^2/2 for the triangle: its upper coordinates must sum to at most B; their product is at most B^2/4. This bound is achieved by [0,B/2]^2. Instead use x=B*q, y=(B-x)*v with q,v in [0,1]. Every setting satisfies the shared constraint and every point in the triangle has a preimage. Recover q=x/B and v=y/(B-x) when x<B; at x=B, y=0 and v is redundant. This is exact coverage, not uniform sampling, independent physical manipulation or certification of an actual printable object.

**Generalization and failure:** for a nonempty set with other couplings, use the exact next-choice set {z : there exists a completion in F of (prefix,z)}. If it can be computed and represented, iterating this construction is sound and covering. The set need not be an interval: a disconnected feasible set cannot be replaced by its bounding interval. Approximations need their own direction/coverage claims. Conditional sliders can collapse dimensions; a continuous decoder cannot cover a disconnected feasible set from a connected input domain. A valid endpoint need not be reachable by a valid transition; check trajectories if relevant. A geometry build or type/schema check is not proof of the original functional, physical or operational constraints. Reparameterization can change sampling bias and editing semantics. If a simple direct construction or exact constraint-native search already meets the need, prefer it. Do not claim this coordinate change invents new physical designs outside F.

Source inspiration (static inspection, no execution): Awesome AI Apps commit `147939c6022029d2ea3caf425f46539df034e372`, `advance_ai_agents/napkin_to_3d_print/cad_agent.py` (blob `7d8cb76dea1a207fed8b4ce16dc393e4f5bab8f3`) requests validity across slider combinations; `cad_runner.py` (blob `9a7b4f69f3e4f0cf8aa997e2fcd330ab550d8386`) resolves individual bounds. `advance_ai_agents/pydantic_game_agent/app/models.py` (blob `a5bc3e59bc92f458192a2f8563365cbd84569bb9`) separates typed specification from realization; `app/safety.py` (blob `aa08b83eafea891660adb627bcf41e031ec838d1`) performs static format/term checks, not a complete behavioral construction proof. The above exact conditional-coordinate operation is a local mathematical adaptation, not an implementation or demonstrated feature of these apps. Its scientific novelty and comparative prompting benefit are unestablished.
